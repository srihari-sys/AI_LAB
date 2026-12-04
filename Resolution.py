import itertools
import re

def fol_to_cnf(formulas):
    cnf_clauses = []
    var_counter = itertools.count(1)

    for formula in formulas:
        expr = re.sub(r'forall\s+[a-z]\s*:?', '', formula).strip()
        vars_found = sorted(set(re.findall(r'\b[a-z]\b', expr)))
        var_map = {v: f"{v}_{next(var_counter)}" for v in vars_found}
        expr = re.sub(r'\b[a-z]\b', lambda m: var_map[m.group(0)], expr)

        if '->' in expr:
            lhs, rhs = [s.strip() for s in expr.split('->')]
            lhs_parts = [p.strip() for p in lhs.split('^')]
            neg_lhs = [p[1:].strip() if p.startswith('~') else f"~{p}" for p in lhs_parts]
            cnf_clauses.append(neg_lhs + [rhs])
        else:
            for part in expr.split('^'):
                cnf_clauses.append([part.strip()])

    return cnf_clauses

def parse_literal(lit_str):
    lit_str = lit_str.strip()
    is_pos = not lit_str.startswith('~')
    if not is_pos:
        lit_str = lit_str[1:].strip()
    pred, args = lit_str.split('(')
    return (is_pos, pred.strip(), tuple(a.strip() for a in args[:-1].split(',')))

def format_literal(lit):
    return f"{'' if lit[0] else '~'}{lit[1]}({', '.join(lit[2])})"

def format_clause(clause):
    return "{}" if not clause else " v ".join(format_literal(l) for l in clause)

def is_var(term):
    return isinstance(term, str) and '_' in term and term[0].islower()

def unify(x, y, theta=None):
    if theta is None: return None
    if x == y: return theta
    if is_var(x): return unify(theta[x], y, theta) if x in theta else {**theta, x: y}
    if is_var(y): return unify(x, theta[y], theta) if y in theta else {**theta, y: x}
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
        return theta
    return None

def resolve(c1, c2):
    resolvents = []
    for l1 in c1:
        for l2 in c2:
            if l1[0] != l2[0] and l1[1] == l2[1]:
                theta = unify(l1[2], l2[2], {})
                if theta is not None:
                    rem = [l for l in c1 if l != l1] + [l for l in c2 if l != l2]
                    new_clause = []
                    for pos, pred, args in rem:
                        lit = (pos, pred, tuple(theta.get(a, a) for a in args))
                        if lit not in new_clause:
                            new_clause.append(lit)
                    resolvents.append((tuple(new_clause), theta))
    return resolvents

def print_proof_tree(clause, history):
    steps = []
    visited = set()

    def trace(c):
        if c in visited or history[c] is None:
            return
        visited.add(c)
        c1, c2, theta = history[c]
        trace(c1)
        trace(c2)
        steps.append((c1, c2, theta, c))

    trace(clause)
    print("\n--- Resolution Proof Steps ---")
    for i, (c1, c2, theta, res) in enumerate(steps, 1):
        sub = f"  [Substitution: {theta}]" if theta else ""
        print(f"Step {i}:")
        print(f"   Clause 1 : {format_clause(c1)}")
        print(f"   Clause 2 : {format_clause(c2)}")
        print(f"   Resolvent: {format_clause(res)}{sub}\n")

def fol_resolution(kb_fol, query):
    cnf_clauses = fol_to_cnf(kb_fol)
    clauses = [tuple(parse_literal(l) for l in c) for c in cnf_clauses]


    q = parse_literal(query)
    neg_query = ((not q[0], q[1], q[2]),)
    clauses.append(neg_query)

    print("Initial CNF Clauses (including Negated Query):")
    for i, c in enumerate(clauses, 1):
        print(f"  {i}. {format_clause(c)}")


    history = {c: None for c in clauses}

    while True:
        new_clauses = []
        for c1, c2 in itertools.combinations(clauses, 2):
            for resolvent, theta in resolve(c1, c2):
                if resolvent not in history:
                    history[resolvent] = (c1, c2, theta)
                    new_clauses.append(resolvent)

                    if len(resolvent) == 0:
                        print_proof_tree(resolvent, history)
                        return True

        if not new_clauses:
            return False
        clauses.extend(new_clauses)

kb_fol = [
    "forall x: food(x) -> likes(John, x)",                   
    "food(Apple) ^ food(vegetables)",                        
    "forall x forall y: eats(x, y) ^ ~killed(x) -> food(y)", 
    "eats(Anil, Peanuts) ^ alive(Anil)",                     
    "forall x: eats(Anil, x) -> eats(Harry, x)",             
    "forall x: ~killed(x) -> alive(x)",                      
    "forall x: alive(x) -> ~killed(x)"                       
]

query = "likes(John, Peanuts)"                               

if fol_resolution(kb_fol, query):
    print(f"Result: PROVED -> '{query}' (Empty clause {{}} derived)")
else:
    print(f"Result: FAILED -> Could not prove '{query}'")
