# Turns what the NPC knows into true/false facts, the planner only works with these

def sense(npc, world):
    return {
        "sees_player": npc.perception.can_see_target,
        "knows_player_position": npc.perception.knows_where_target_is(),
        "has_ammo": npc.weapon.ammo_in_mag > 0,
        "can_reload": npc.weapon.reserve_ammo > 0,
        "player_dead": not world.player.alive(),
    }
