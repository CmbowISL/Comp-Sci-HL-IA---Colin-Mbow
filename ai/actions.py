# Everything the NPC can do. Each action says what has to be true before it can start (needs),
# what it makes true once it's done (gives) and how much it costs, the planner chains them into a plan
# Adding a new behaviour later only means adding a new action here, e.g. taking cover or picking up health
from player_configs import NPC_REACTION_TIME

# What an action gives back every frame
RUNNING = "running"
DONE = "done"
FAILED = "failed" # Something changed, so the brain makes a new plan

class Action:
    name = "Action"
    needs = {}
    gives = {}
    cost = 1 # The planner picks the cheapest plan

    def start(self, npc, world): # Runs once when the action begins
        pass

    def update(self, npc, world, dt): # Runs every frame until it gives back DONE or FAILED
        return DONE

class Search(Action): # Walk around the map until it sees the player
    name = "Search"
    needs = {"knows_player_position": False}
    gives = {"knows_player_position": True}
    cost = 2

    def start(self, npc, world):
        self.spot = world.nav_grid.random_point()

    def update(self, npc, world, dt):
        if npc.perception.knows_where_target_is():
            npc.stop()
            return DONE
        if npc.move_to(self.spot, dt, world): # Got there and found nothing, so try somewhere else
            self.spot = world.nav_grid.random_point()
        return RUNNING

class MoveIntoSight(Action): # Go to where the player was last seen until they're in sight
    name = "Move into sight"
    needs = {"knows_player_position": True}
    gives = {"sees_player": True}

    def update(self, npc, world, dt):
        perception = npc.perception
        if perception.can_see_target:
            npc.stop()
            return DONE
        if not perception.knows_where_target_is(): # Forgot where they were
            return FAILED
        if npc.move_to(perception.last_seen_pos, dt, world): # Got there and they're gone
            perception.forget()
            return FAILED
        return RUNNING

class Attack(Action):
    name = "Attack"
    needs = {"sees_player": True, "has_ammo": True}
    gives = {"player_dead": True}

    def update(self, npc, world, dt):
        if not world.player.alive():
            return DONE
        if not npc.perception.can_see_target or npc.weapon.is_empty(): # Lost sight or ran out of ammo
            return FAILED
        npc.stop()
        if npc.perception.time_in_sight >= NPC_REACTION_TIME: # Has had time to react
            npc.fire_at(world.player.pos, world)
        else:
            npc.aim_at(world.player.pos)
        return RUNNING

class Reload(Action):
    name = "Reload"
    needs = {"has_ammo": False, "can_reload": True}
    gives = {"has_ammo": True}

    def start(self, npc, world):
        npc.reload()

    def update(self, npc, world, dt):
        if npc.weapon.is_reloading():
            return RUNNING
        if npc.weapon.is_empty(): # The reload didn't happen
            return FAILED
        return DONE

def all_actions():
    return [Search(), MoveIntoSight(), Attack(), Reload()]
