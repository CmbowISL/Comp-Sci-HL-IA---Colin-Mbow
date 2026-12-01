# What the NPC wants, and how much it wants it right now, the goal with the highest priority wins

class Goal:
    name = "Goal"
    wants = {} # Facts that have to be true for the goal to be reached

    def priority(self, facts): # How much it wants this goal right now
        return 0

class EliminatePlayer(Goal):
    name = "Eliminate player"
    wants = {"player_dead": True}

    def priority(self, facts):
        return 1

class RecoverHealth(Goal):
    name = "Recover health"
    wants = {"low_health": False}

    def priority(self, facts): # Beats Eliminate player (1), but only when it's hurt and there's something to heal with
        if facts["low_health"] and facts["health_item_available"]:
            return 2
        return 0

def all_goals():
    return [EliminatePlayer(), RecoverHealth()]
