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
        self.goal = None
        self.plan = []
        self.facts = {}
        self.replan_timer = 0

    def update(self, world, dt):
        facts = sense(self.npc, world)
        self.replan_timer -= dt
        if facts != self.facts or self.replan_timer <= 0 or not self.plan:
            self.facts = facts
            self.make_plan(world)

        if not self.plan:
            return
        result = self.plan[0].update(self.npc, world, dt)
        if result == DONE:
            self.plan.pop(0)
            if self.plan:
                self.plan[0].start(self.npc, world)
        elif result == FAILED:
            self.plan = []

    def make_plan(self, world):
        self.replan_timer = NPC_REPLAN_TIME
        self.goal = max(self.goals, key=lambda goal: goal.priority(self.facts))
        new_plan = plan(self.facts, self.goal, self.actions)
        current = self.plan[0] if self.plan else None
        if new_plan and new_plan[0] is current:
            self.plan = new_plan
            return
        self.plan = new_plan
        if self.plan:
            self.plan[0].start(self.npc, world)

    def describe(self):
        goal = self.goal.name if self.goal else "none"
        steps = " -> ".join(action.name for action in self.plan) or "nothing"
        return goal + ": " + steps
