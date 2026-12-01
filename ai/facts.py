# Turns what the NPC knows into true/false facts, the planner only works with these
from player_configs import NPC_LOW_HEALTH

def sense(npc, world):
    return {
        "sees_player": npc.perception.can_see_target,
        "knows_player_position": npc.perception.knows_where_target_is(),
        "has_ammo": npc.weapon.ammo_in_mag > 0,
        "can_reload": npc.weapon.reserve_ammo > 0,
        "low_health": npc.health <= NPC_LOW_HEALTH,
        "health_item_available": len(world.active_pickups("health")) > 0,
        "ammo_item_available": len(world.active_pickups("ammo")) > 0,
        "player_dead": not world.player.alive(),
    }
