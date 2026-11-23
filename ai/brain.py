# The NPC's brain, every frame it senses, decides, plans and acts
from player_configs import NPC_REPLAN_TIME
from ai.facts import sense
from ai.goals import all_goals
from ai.actions import all_actions, DONE, FAILED
from ai.planner import plan

class Brain:
    def __init__(self, npc):
        self.npc = npc
        self.goals = all_goals()
        self.actions = all_actions()
        self.goal = None # What it wants right now
        self.plan = [] # Actions left to do, the first one is the one it's doing
        self.facts = {}
        self.replan_timer = 0

    def update(self, world, dt):
        facts = sense(self.npc, world) # Sense
        self.replan_timer -= dt
        if facts != self.facts or self.replan_timer <= 0 or not self.plan: # Something changed, so think again
            self.facts = facts
            self.make_plan(world) # Decide and plan

        if not self.plan: # Nothing it can do right now
            return
        result = self.plan[0].update(self.npc, world, dt) # Act
        if result == DONE:
            self.plan.pop(0)
            if self.plan:
                self.plan[0].start(self.npc, world)
        elif result == FAILED:
            self.plan = [] # Makes a new plan next frame

    def make_plan(self, world):
        self.replan_timer = NPC_REPLAN_TIME
        self.goal = max(self.goals, key=lambda goal: goal.priority(self.facts)) # The goal it wants most
        new_plan = plan(self.facts, self.goal, self.actions)
        current = self.plan[0] if self.plan else None
        if new_plan and new_plan[0] is current: # Same first step as before, so keep doing it instead of restarting it
            self.plan = new_plan
            return
        self.plan = new_plan
        if self.plan:
            self.plan[0].start(self.npc, world)

    def describe(self): # Goal and plan as text, for testing and the debug view later
        goal = self.goal.name if self.goal else "none"
        steps = " -> ".join(action.name for action in self.plan) or "nothing"
        return goal + ": " + steps
