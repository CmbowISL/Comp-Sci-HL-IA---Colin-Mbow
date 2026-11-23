# What the NPC wants, and how much it wants it right now, the goal with the highest priority wins
# More goals get added here later, e.g. recovering health once there are health packs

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

def all_goals():
    return [EliminatePlayer()]
