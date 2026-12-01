import itertools
import re

# --- 1. Representation & Parsing ---
# Convention: lowercase strings are variables (e.g., 'x', 'p'), capitalized are constants/predicates.
def is_var(term):
    return isinstance(term, str) and term[0].islower()

def parse_atom(atom_str):
    # Parses "Predicate(arg1, arg2)" -> ('Predicate', ('arg1', 'arg2'))
    match = re.match(r"(\w+)\(([^)]+)\)", atom_str.strip())
    pred = match.group(1)
    args = tuple(arg.strip() for arg in match.group(2).split(","))
    return (pred, args)

def subst(theta, atom):
    # Applies substitution dictionary theta to an atom
    pred, args = atom
    new_args = tuple(theta.get(arg, arg) for arg in args)
    return (pred, new_args)

# --- 2. Unification & Standardization ---
def unify(x, y, theta=None):
    if theta is None:
        theta = {}
    if theta is False:
        return False
    if x == y:
        return theta
    if is_var(x):
        return unify_var(x, y, theta)
    if is_var(y):
        return unify_var(y, x, theta)
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        if x[0] != y[0]: # Predicate names must match
            return False
        for a, b in zip(x[1], y[1]):
            theta = unify(a, b, theta)
            if theta is False:
                return False
        return theta
    return False

def unify_var(var, val, theta):
    if var in theta:
        return unify(theta[var], val, theta)
    if val in theta:
        return unify(var, theta[val], theta)
    new_theta = theta.copy()
    new_theta[var] = val
    return new_theta

var_counter = itertools.count(1)
def standardize_variables(rule):
    # Replaces variables in a rule with unique ones (e.g., x -> x_1)
    premises, conclusion = rule
    mapping = {}
    def rename(atom):
        pred, args = atom
        new_args = []
        for arg in args:
            if is_var(arg):
                if arg not in mapping:
                    mapping[arg] = f"{arg}_{next(var_counter)}"
                new_args.append(mapping[arg])
            else:
                new_args.append(arg)
        return (pred, tuple(new_args))
    return ([rename(p) for p in premises], rename(conclusion))

# --- 3. FOL-FC-ASK Algorithm (Image 1) ---
def fol_fc_ask(facts, rules, query):
    # Check if query is already in initial facts
    for fact in facts:
        phi = unify(fact, query)
        if phi is not False:
            return phi

    while True:
        new_facts = set()
        for rule in rules:
            premises, conclusion = standardize_variables(rule)
            
            # Find all substitutions theta that satisfy all premises using current facts
            for fact_combo in itertools.product(facts, repeat=len(premises)):
                theta = {}
                for p, f in zip(premises, fact_combo):
                    theta = unify(p, f, theta)
                    if theta is False:
                        break
                
                if theta is not False:
                    q_prime = subst(theta, conclusion)
                    # Add if not already known
                    if q_prime not in facts and q_prime not in new_facts:
                        new_facts.add(q_prime)
                        phi = unify(q_prime, query)
                        if phi is not False:
                            return phi  # Query proved!
        
        if not new_facts:
            return False  # No new facts inferred, query cannot be proved
        facts.update(new_facts)

# --- 4. Knowledge Base Setup (Image 2: Robert Problem) ---
if __name__ == "__main__":
    # Initial Atomic Facts (KB)
    facts = {
        parse_atom("Owns(A, T1)"),
        parse_atom("Missile(T1)"),
        parse_atom("American(Robert)"),
        parse_atom("Enemy(A, America)")
    }

    # Definite Clauses: ([Premises], Conclusion)
    rules = [
        # American(p) ^ Weapon(q) ^ Sells(p, q, r) ^ Hostile(r) => Criminal(p)
        ([parse_atom("American(p)"), parse_atom("Weapon(q)"), 
          parse_atom("Sells(p, q, r)"), parse_atom("Hostile(r)")], 
          parse_atom("Criminal(p)")),
        
        # Missile(x) ^ Owns(A, x) => Sells(Robert, x, A)
        ([parse_atom("Missile(x)"), parse_atom("Owns(A, x)")], 
          parse_atom("Sells(Robert, x, A)")),
        
        # Missile(x) => Weapon(x)
        ([parse_atom("Missile(x)")], 
          parse_atom("Weapon(x)")),
        
        # Enemy(x, America) => Hostile(x)
        ([parse_atom("Enemy(x, America)")], 
          parse_atom("Hostile(x)"))
    ]

    query = parse_atom("Criminal(Robert)")

    result = fol_fc_ask(facts, rules, query)
    
    print("Query:", query)
    if result is not False:
        print("Result: PROVED! (Substitution:", result, ")")
    else:
        print("Result: FALSE (Cannot be proved)")
