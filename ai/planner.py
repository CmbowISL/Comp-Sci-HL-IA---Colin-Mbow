# The GOAP planner, finds the cheapest list of actions that gets from the facts now to what the goal wants
# It searches like A*, but through imagined versions of the facts instead of squares on the map
import heapq

MAX_PLAN_LENGTH = 6 # Stops it searching forever when the goal can't be reached

def conditions_met(facts, conditions): # Is every condition true in these facts?
    for key, value in conditions.items():
        if facts.get(key) != value:
            return False
    return True

def plan(facts, goal, actions): # Gives back a list of actions, or [] if the goal can't be reached
    open_list = [(0, 0, facts, [])] # (cost so far, tie breaker, imagined facts, actions to get there)
    counter = 0
    checked = set() # Facts already looked at, so it doesn't go round in circles
    while open_list:
        cost, _, state, actions_so_far = heapq.heappop(open_list) # Cheapest one first
        if conditions_met(state, goal.wants):
            return actions_so_far
        key = frozenset(state.items())
        if key in checked or len(actions_so_far) >= MAX_PLAN_LENGTH:
            continue
        checked.add(key)
        for action in actions:
            if conditions_met(state, action.needs):
                new_state = dict(state)
                new_state.update(action.gives) # Imagining what the facts would be after doing the action
                counter += 1
                heapq.heappush(open_list, (cost + action.cost, counter, new_state, actions_so_far + [action]))
    return []
