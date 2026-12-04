import math

pruned_nodes = []

def terminal_test(state):
    return isinstance(state, int)

def utility(state):
    return state

def max_value(state, alpha, beta, node_name="Root"):
    if terminal_test(state):
        return utility(state), [f"Leaf({state})"]

    v = -math.inf
    best_path = []

    for i, child in enumerate(state):
        child_label = "Left" if i == 0 else "Right"
        child_name = f"{node_name} -> {child_label}"
        child_val, child_path = min_value(child, alpha, beta, child_name)

        if child_val > v:
            v = child_val
            best_path = [f"MAX[{v}]"] + child_path

        if v >= beta:
            if i + 1 < len(state):
                pruned_nodes.append((f"{node_name} -> Right", state[i+1:], f"v ({v}) >= beta ({beta})"))
            return v, best_path

        alpha = max(alpha, v)

    return v, best_path

def min_value(state, alpha, beta, node_name="Root"):
    if terminal_test(state):
        return utility(state), [f"Leaf({state})"]

    v = math.inf
    best_path = []

    for i, child in enumerate(state):
        child_label = "Left" if i == 0 else "Right"
        child_name = f"{node_name} -> {child_label}"
        child_val, child_path = max_value(child, alpha, beta, child_name)

        if child_val < v:
            v = child_val
            best_path = [f"MIN[{v}]"] + child_path

        if v <= alpha:
            if i + 1 < len(state):
                pruned_nodes.append((f"{node_name} -> Right", state[i+1:], f"v ({v}) <= alpha ({alpha})"))
            return v, best_path

        beta = min(beta, v)

    return v, best_path

def alpha_beta_search(state):
    return max_value(state, -math.inf, math.inf)


game_tree = [
    [
        [10, 9],
        [14, 18]
    ],
    [
        [5, 4],
        [50, 3]
    ]
]

root_value, optimal_path = alpha_beta_search(game_tree)


print(f"Optimal Root Value (MAX) : {root_value}")
print(f"Optimal Path             : {' -> '.join(optimal_path)}")
print("-" * 55)
print("Pruned (Cutoff) Branches:")
for idx, (branch, nodes, condition) in enumerate(pruned_nodes, 1):

    flat_nodes = [n for sub in nodes for n in (sub if isinstance(sub, list) else [sub])]
    print(f"  {idx}. Branch    : {branch}")
    print(f"     Nodes     : {flat_nodes}")
    print(f"     Condition : {condition}\n")
print("=" * 55)
