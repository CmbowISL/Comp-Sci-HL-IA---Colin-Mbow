import heapq

MAX_PLAN_LENGTH = 6

def conditions_met(facts, conditions):
    for key, value in conditions.items():
        if facts.get(key) != value:
            return False
    return True

def plan(facts, goal, actions):
    open_list = [(0, 0, facts, [])]
    counter = 0
    checked = set()
    while open_list:
        cost, _, state, actions_so_far = heapq.heappop(open_list)
        if conditions_met(state, goal.wants):
            return actions_so_far
        key = frozenset(state.items())
        if key in checked or len(actions_so_far) >= MAX_PLAN_LENGTH:
            continue
        checked.add(key)
        for action in actions:
            if conditions_met(state, action.needs):
                new_state = dict(state)
                new_state.update(action.gives)
                counter += 1
                heapq.heappush(open_list, (cost + action.cost, counter, new_state, actions_so_far + [action]))
    return []
