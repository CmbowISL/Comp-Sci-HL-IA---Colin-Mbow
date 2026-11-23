# What the NPC knows about the player, it only knows what it has actually seen
from player_configs import NPC_MEMORY_TIME

class Perception:
    def __init__(self):
        self.can_see_target = False
        self.last_seen_pos = None # Where it last saw the target, None = no idea where they are
        self.time_since_seen = 0 # Seconds since it last saw the target
        self.time_in_sight = 0 # Seconds the target has been in sight without a break, used for reaction time

    def knows_where_target_is(self):
        return self.last_seen_pos is not None

    def forget(self): # Used when it gets to where it last saw the target and they're gone
        self.last_seen_pos = None

    def update(self, observer, target, world, dt):
        if target.alive() and world.has_line_of_sight(observer.pos, target.pos):
            self.can_see_target = True
            self.last_seen_pos = target.pos.copy() # A copy, so it doesn't keep following the target after losing sight
            self.time_since_seen = 0
            self.time_in_sight += dt
        else:
            self.can_see_target = False
            self.time_in_sight = 0
            self.time_since_seen += dt
            if self.time_since_seen > NPC_MEMORY_TIME: # Too long ago, so it forgets
                self.forget()
