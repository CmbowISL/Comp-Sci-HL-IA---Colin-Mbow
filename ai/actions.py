from player_configs import NPC_REACTION_TIME, NPC_LOW_HEALTH

RUNNING = "running"
DONE = "done"
FAILED = "failed"

class Action:
    name = "Action"
    needs = {}
    gives = {}
    cost = 1

    def start(self, npc, world):
        pass

    def update(self, npc, world, dt):
        return DONE

class Search(Action):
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
        if npc.move_to(self.spot, dt, world):
            self.spot = world.nav_grid.random_point()
        return RUNNING

class MoveIntoSight(Action):
    name = "Move into sight"
    needs = {"knows_player_position": True}
    gives = {"sees_player": True}

    def update(self, npc, world, dt):
        perception = npc.perception
        if perception.can_see_target:
            npc.stop()
            return DONE
        if not perception.knows_where_target_is():
            return FAILED
        if npc.move_to(perception.last_seen_pos, dt, world):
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
        if not npc.perception.can_see_target or npc.weapon.is_empty():
            return FAILED
        npc.stop()
        if npc.perception.time_in_sight >= NPC_REACTION_TIME:
            npc.fire_at(world.player.pos, world)
        else:
            npc.aim_at(world.player.pos)
        return RUNNING

class TakeCover(Action):
    name = "Take cover"
    needs = {"sees_player": True}
    gives = {"sees_player": False}

    def start(self, npc, world):
        self.threat = npc.perception.last_seen_pos
        self.spot = find_cover(npc, world, self.threat)

    def update(self, npc, world, dt):
        if not npc.perception.can_see_target:
            npc.stop()
            return DONE
        if self.spot is None:
            return FAILED
        if npc.move_to(self.spot, dt, world, avoid=self.threat):
            return FAILED
        return RUNNING

class Reload(Action):
    name = "Reload"
    needs = {"has_ammo": False, "can_reload": True, "sees_player": False}
    gives = {"has_ammo": True}

    def start(self, npc, world):
        npc.reload()

    def update(self, npc, world, dt):
        if npc.weapon.is_reloading():
            return RUNNING
        if npc.weapon.is_empty():
            return FAILED
        return DONE

class PickUpHealth(Action):
    name = "Pick up health"
    needs = {"low_health": True, "health_item_available": True, "sees_player": False}
    gives = {"low_health": False}

    def update(self, npc, world, dt):
        healed = npc.health > NPC_LOW_HEALTH
        return go_to_pickup(npc, world, dt, "health", done=healed)

class GetAmmo(Action):
    name = "Get ammo"
    needs = {"can_reload": False, "ammo_item_available": True, "sees_player": False}
    gives = {"can_reload": True}

    def update(self, npc, world, dt):
        has_spare_ammo = npc.weapon.reserve_ammo > 0
        return go_to_pickup(npc, world, dt, "ammo", done=has_spare_ammo)


def go_to_pickup(npc, world, dt, kind, done):
    if done:
        npc.stop()
        return DONE
    items = world.active_pickups(kind)
    if not items:
        return FAILED
    nearest = min(items, key=lambda item: npc.pos.distance_to(item.pos))
    npc.move_to(nearest.pos, dt, world, avoid=npc.perception.last_seen_pos)
    return RUNNING

def find_cover(npc, world, threat):
    if threat is None:
        return None
    nav = world.nav_grid
    best = None
    best_distance = 0
    for column in range(nav.columns):
        for row in range(nav.rows):
            if not nav.walkable((column, row)):
                continue
            spot = nav.cell_to_pos((column, row))
            distance = npc.pos.distance_to(spot)
            if best is None or distance < best_distance:
                if body_hidden(world, threat, spot, npc.radius):
                    best = spot
                    best_distance = distance
    return best

def body_hidden(world, threat, spot, radius):
    for dx in (-radius, 0, radius):
        for dy in (-radius, 0, radius):
            if world.has_line_of_sight(threat, (spot.x + dx, spot.y + dy)):
                return False
    return True

def all_actions():
    return [Search(), MoveIntoSight(), Attack(), TakeCover(), Reload(), PickUpHealth(), GetAmmo()]
