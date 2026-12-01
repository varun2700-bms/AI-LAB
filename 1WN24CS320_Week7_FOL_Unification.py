def unify(x, y, theta={}):
    if theta is None: return None
    elif x == y: return theta
    elif isinstance(x, str) and x[0].islower(): return unify_var(x, y, theta)
    elif isinstance(y, str) and y[0].islower(): return unify_var(y, x, theta)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        return unify(x[1:], y[1:], unify(x[0], y[0], theta))
    return None

def unify_var(var, val, theta):
    if var in theta: return unify(theta[var], val, theta)
    elif isinstance(val, str) and val in theta: return unify(var, theta[val], theta)
    elif isinstance(val, list) and any(var in str(item) for item in val): return None  # Occurs check
    else: return {**theta, var: val}

# Example: Eats(x, Apple) and Eats(Riya, y)
expr1 = ['Eats', 'x', 'Apple']
expr2 = ['Eats', 'Riya', 'y']

subst = unify(expr1, expr2)
print("Substitutions:", subst)
# Output: Substitutions: {'x': 'Riya', 'y': 'Apple'}