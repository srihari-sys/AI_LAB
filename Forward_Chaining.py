import itertools

def parse(atom):
    pred, args = atom.split('(')
    return pred.strip(), tuple(a.strip() for a in args[:-1].split(','))

def format_atom(atom):
    return f"{atom[0]}({', '.join(atom[1])})"

def is_var(term):
    return isinstance(term, str) and term[0].islower()

def unify(x, y, theta=None):
    if theta is None:
        return None
    if x == y:
        return theta
    if is_var(x):
        return unify(theta[x], y, theta) if x in theta else {**theta, x: y}
    if is_var(y):
        return unify(x, theta[y], theta) if y in theta else {**theta, y: x}
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
        return theta
    return None

def standardize(premises, conclusion, step):

    rename = lambda a: (a[0], tuple(f"{t}_{step}" if is_var(t) else t for t in a[1]))
    return [rename(p) for p in premises], rename(conclusion)

def forward_chaining(facts, rules, query):
    kb = {parse(f) for f in facts}
    parsed_rules = [([parse(p) for p in prems], parse(conc)) for prems, conc in rules]
    goal = parse(query)

    print("Initial Knowledge Base:")
    for f in facts:
        print(f"  - {f}")

    if goal in kb:
        return True

    iteration = 1
    while True:
        new_facts = set()
        print(f"\nStep {iteration}:")

        for idx, (prems, conc) in enumerate(parsed_rules):
            s_prems, s_conc = standardize(prems, conc, f"{iteration}_{idx}")

            for combo in itertools.product(kb, repeat=len(s_prems)):
                theta = {}
                for p, f in zip(s_prems, combo):
                    theta = unify(p, f, theta)
                    if theta is None:
                        break

                if theta is not None:
                    inferred = (s_conc[0], tuple(theta.get(a, a) for a in s_conc[1]))
                    if inferred not in kb and inferred not in new_facts:
                        new_facts.add(inferred)
                        matched = " ^ ".join(format_atom(f) for f in combo)
                        print(f"  Derived: {format_atom(inferred)}  [from {matched}]")
                        if inferred == goal:
                            return True

        if not new_facts:
            print("  No new facts derived.")
            return False

        kb.update(new_facts)
        iteration += 1

facts = [
    "American(Robert)",
    "Enemy(A, America)",
    "Owns(A, T1)",
    "Missile(T1)"
]

rules = [
    (["Missile(x)"], "Weapon(x)"),
    (["Enemy(x, America)"], "Hostile(x)"),
    (["Missile(x)", "Owns(A, x)"], "Sells(Robert, x, A)"),
    (["American(p)", "Weapon(q)", "Sells(p, q, r)", "Hostile(r)"], "Criminal(p)")
]

query = "Criminal(Robert)"

if forward_chaining(facts, rules, query):
    print(f"\nResult: PROVED -> {query}")
else:
    print(f"\nResult: FAILED -> {query}")
