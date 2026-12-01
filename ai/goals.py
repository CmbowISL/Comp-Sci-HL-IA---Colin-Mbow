class Goal:
    name = "Goal"
    wants = {}

    def priority(self, facts):
        return 0

class EliminatePlayer(Goal):
    name = "Eliminate player"
    wants = {"player_dead": True}

    def priority(self, facts):
        return 1

class RecoverHealth(Goal):
    name = "Recover health"
    wants = {"low_health": False}

    def priority(self, facts):
        if facts["low_health"] and facts["health_item_available"]:
            return 2
        return 0

def all_goals():
    return [EliminatePlayer(), RecoverHealth()]
