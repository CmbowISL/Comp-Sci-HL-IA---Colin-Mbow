# Smart NPC CS27

A top-down shooter in Python and pygame where you fight one NPC. The NPC is not scripted: every half second it looks at what it knows, picks a goal, and plans the cheapest list of actions that reaches it (goal-oriented action planning, or GOAP). It only knows what it has actually seen, the same as you.

This project is a teaching example of an IB Computer Science HL internal assessment product. Every file is short, so it can be read from top to bottom. The explanations that used to be code comments are kept in a separate document.

## Running it

```
pip install pygame
python main.py
```

Needs Python 3.10 or newer. If the computer has no sound card the game still runs, just silently.

| Key | What it does |
| --- | --- |
| W A S D | Move |
| Mouse | Aim |
| Left click (hold) | Shoot |
| R | Reload |
| Esc | Pause, or close a menu |
| F1 | Show or hide what the NPC is thinking |

## Where to start reading

1. `main.py`: the game loop and the five game states. Everything else is called from here.
2. `game_configs.py`, `player_configs.py`, `user_settings.py`: every number the game uses, and the settings the player can change.
3. `game/world.py`, then `character.py`, `player.py`, `weapon.py`, `bullet.py`: the rules of a match.
4. `game/navigation.py`: A* pathfinding.
5. `game/perception.py` and `game/npc.py`: what the NPC knows and how it moves.
6. `ai/facts.py`, `goals.py`, `actions.py`, `planner.py`, `brain.py`: how the NPC decides, in that order.
7. `UI/`: drawing, the fog of war, the HUD, menus and sound.

## How the code is organised

| Folder or file | Job |
| --- | --- |
| `main.py` | Runs the loop, owns the game state, turns menu commands into state changes |
| `game/` | The rules: map, characters, guns, bullets, pickups, pathfinding, what the NPC can see. Never draws anything |
| `ai/` | How the NPC decides what to do |
| `UI/` | Everything the player sees or hears. Only reads the match, never changes it |
| `game_configs.py`, `player_configs.py` | Fixed values the player never changes |
| `user_settings.py` | Settings the player changes, saved to `settings.json` |

Four rules keep the parts separate:

1. Only `main.py` changes the game state. A button returns a command such as `"start"`, and the loop decides what it means.
2. The `game` folder never draws or plays sounds. When something happens it adds an event (`"shoot"`, `"hit"`, `"pickup"`) to `world.events`, and `main.py` plays a sound for each one.
3. Sizes and positions are fractions of the window (0.5 = halfway across). They become pixels once, when a match starts, so the game fits any screen.
4. The NPC never reads the player's real position. It only gets what its `Perception` has seen.

## The ideas behind it

### The game loop and states

Every frame: read input, change state, update the match, draw. The state is one of `main_menu`, `playing`, `paused`, `settings` or `game_over`, and only `playing` updates the match, which is why pausing freezes it.

### Moving and sliding along walls

A character moves one axis at a time and is pushed back out of any wall it walked into on that axis. Moving both axes at once would make it stick when it walks diagonally into a wall (`game/character.py`).

### Bullets and line of sight

A bullet moves about 15 pixels a frame, so it checks the whole line it travelled, not just where it landed, or it could skip over a thin wall. `World.has_line_of_sight` uses the same check. It always puts the two points in the same order, because pygame's `clipline` can give a different answer for a line that just touches a corner depending on which end it starts from. Without that, the NPC could sometimes shoot a player who couldn't see it.

### Fog of war

What the player can see only changes at the corners of walls. So `UI/fog.py` fires a ray at every corner (and a tiny angle either side, to see past it), stops each ray at the first wall it hits, and sorts the hit points by angle. Those points are the corners of the shape the player can see. Each time the player moves, the fog image is filled dark and that shape is cleared. The walls are drawn on top of the fog, so the whole map is always shown; the fog only hides the NPC and bullets that are out of sight.

### A* pathfinding

The window is split into squares about 24 pixels wide, and any square too close to a wall for a body to fit is blocked (`game/navigation.py`). A* always expands the square with the lowest *cost so far + straight-line guess of the cost left*, so it finds the shortest route without searching the whole map. Two extras:

- **Danger cost:** when the NPC wants to stay hidden, squares the player can see cost 4 more, so A* goes round them if there's a sensible way.
- **Smoothing:** points the NPC can skip by walking in a straight line are removed, so it doesn't zig-zag.

### How the NPC decides (GOAP)

**Facts** (`ai/facts.py`) are true/false statements about the situation: `sees_player`, `knows_player_position`, `has_ammo`, `can_reload`, `low_health`, `health_item_available`, `ammo_item_available`, `player_dead`.

**Goals** (`ai/goals.py`) say which facts the NPC wants, and how much it wants them right now:

| Goal | Wants | Priority |
| --- | --- | --- |
| Eliminate player | `player_dead` | 1 |
| Recover health | `low_health` false | 2 when hurt and a health pack exists, otherwise 0 |

**Actions** (`ai/actions.py`) say what they need, what they give, and what they cost:

| Action | Needs | Gives | Cost |
| --- | --- | --- | --- |
| Search | doesn't know where the player is | knows where the player is | 2 |
| Move into sight | knows where the player is | sees the player | 1 |
| Attack | sees the player, has ammo | player dead | 1 |
| Take cover | sees the player | doesn't see the player | 1 |
| Reload | magazine empty, spare ammo, not seen | has ammo | 1 |
| Pick up health | low health, a health pack exists, not seen | not low health | 1 |
| Get ammo | no spare ammo, an ammo box exists, not seen | spare ammo | 1 |

The **planner** (`ai/planner.py`) searches through *imagined* versions of the facts, cheapest first, until the goal's wants are true, so it's like A* but over states instead of squares. The **brain** (`ai/brain.py`) re-plans whenever a fact changes, and otherwise every half second.

None of these plans is written anywhere in the code. They come out of the planner:

| Situation (same NPC, same place) | Plan |
| --- | --- |
| Sees the player, healthy, has ammo | Attack |
| Sees the player, magazine empty | Take cover → Reload → Move into sight → Attack |
| Sees the player, no ammo at all | Take cover → Get ammo → Reload → Move into sight → Attack |
| Sees the player, low health | Take cover → Pick up health |
| Low health, no health packs left | Attack |
| Doesn't know where the player is | Search → Move into sight → Attack |

### Adding a new behaviour

Write one new `Action` class in `ai/actions.py` and add it to `all_actions()`. Nothing else changes: the planner uses it as soon as it's the cheapest way to reach a goal. For example, a retreat that gets the NPC out of sight when it's losing:

```python
class Retreat(Action):
    name = "Retreat"
    needs = {"low_health": True, "sees_player": True}
    gives = {"sees_player": False}
    cost = 2
    ...
```

## Things to try

- Change `NPC_REACTION_TIME` and `NPC_AIM_ERROR` in `player_configs.py` and see how hard the NPC gets.
- Add a second level to `game/levels.py` (walls are fractions of the window).
- Let the NPC hear gunshots: when `"shoot"` is in `world.events`, tell its `Perception` roughly where the shot came from.
- Make the NPC move sideways while it attacks instead of standing still.
- Smooth the danger-aware paths without letting them cut through the player's view.

## How it was tested

Each success criterion was tested headless (no window) with scripted input, at 800 × 600, 1512 × 861 and 2560 × 1440:

| # | Success criterion | Result |
| --- | --- | --- |
| 1 | Move, aim, shoot, reload | 4 shots a second, walls stop the player and bullets |
| 2 | Fits any screen | All walls and items inside the window at all three sizes |
| 3 | Path built at runtime | A route round the walls, found in 2 to 3 ms, changes when the target moves |
| 4 | Only knows what it sees | Goes to where it last saw the player, forgets after 6 s |
| 5 | Decides from its situation | The six plans in the table above |
| 6 | Heals when losing | On 30 health: takes cover, picks up health (30 → 70), comes back and attacks |
| 7 | Match end | "You win!" or "You lose", and Play again, Main menu and Exit all work |
| 8 | Menus and settings | Every button and Esc work; volume, fog of war and debug view are saved to `settings.json` |
| 9 | HUD and debug view | Health and ammo always shown; F1 shows the NPC's goal, plan and path |
| 10 | 60 FPS | Over 4,849 frames of real fights: median 1.1 ms, worst 4.2 ms (the budget is 16.7 ms) |

Against a simple player bot that shoots back, the player won 4 of 6 fights and the NPC won 2. The NPC used every action except Get ammo, because it never ran out of spare rounds in those fights; the planner test above covers it.

## Known limitations

- Characters collide as squares, though they're drawn as circles.
- A bullet hits a character based on where it ends each frame, so at a very low frame rate it could pass through one.
- The NPC stands still while it attacks.
- Items in places the player saw earlier show whether they're there *now*, which is a small leak of information.
- There is no music, only sound effects.
