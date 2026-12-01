from player_configs import NPC_MEMORY_TIME

class Perception:
    def __init__(self):
        self.can_see_target = False
        self.last_seen_pos = None
        self.time_since_seen = 0
        self.time_in_sight = 0

    def knows_where_target_is(self):
        return self.last_seen_pos is not None

    def forget(self):
        self.last_seen_pos = None

    def update(self, observer, target, world, dt):
        if target.alive() and world.has_line_of_sight(observer.pos, target.pos):
            self.can_see_target = True
            self.last_seen_pos = target.pos.copy()
            self.time_since_seen = 0
            self.time_in_sight += dt
        else:
            self.can_see_target = False
            self.time_in_sight = 0
            self.time_since_seen += dt
            if self.time_since_seen > NPC_MEMORY_TIME:
                self.forget()
