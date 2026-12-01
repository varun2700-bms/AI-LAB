import itertools

# Define propositional variables P, Q, R truth values
truth_values = [True, False]

# Store rows for the truth table
table = []
kb_true_models = []

# Headers for display
headers = ["P", "Q", "R", "Q -> P", "P -> ~Q", "Q v R", "KB"]
col_widths = [7, 7, 7, 10, 10, 10, 7]

# Generate truth table
for P, Q, R in itertools.product(truth_values, repeat=3):
    s1 = (not Q) or P        # Q -> P
    s2 = (not P) or (not Q)  # P -> ~Q
    s3 = Q or R              # Q v R
    
    kb = s1 and s2 and s3    # KB is True if all sentences in KB are True
    
    table.append({
        'P': P, 'Q': Q, 'R': R,
        's1': s1, 's2': s2, 's3': s3, 'KB': kb
    })
    
    if kb:
        kb_true_models.append((P, Q, R))

# ---------------------------------------------------------
# OUTPUT 1: Truth Table
# ---------------------------------------------------------
print("=" * 65)
print("i) TRUTH TABLE")
print("=" * 65)

header_line = " ".join(f"{h:<{w}}" for h, w in zip(headers, col_widths))
print(header_line)
print("-" * 65)

for row in table:
    line = [
        f"{str(row['P']):<7}",
        f"{str(row['Q']):<7}",
        f"{str(row['R']):<7}",
        f"{str(row['s1']):<10}",
        f"{str(row['s2']):<10}",
        f"{str(row['s3']):<10}",
        f"{str(row['KB']):<7}"
    ]
    print(" ".join(line))

print("\nModels where KB is True:")
for m in kb_true_models:
    print(f"  -> P = {m[0]}, Q = {m[1]}, R = {m[2]}")

# ---------------------------------------------------------
# OUTPUT 2: Entailment Checks
# ---------------------------------------------------------
print("\n" + "=" * 65)
print("ENTAILMENT QUESTIONS")
print("=" * 65)

# Helper function to test if KB |= sentence
def check_entailment(eval_func):
    return all(eval_func(P, Q, R) for P, Q, R in kb_true_models)

# ii) Does KB entail R?
entails_ii = check_entailment(lambda P, Q, R: R)
print(f"ii) Does KB entail R? {'YES' if entails_ii else 'NO'}")
print(f"    Reasoning: In all models where KB is True, R is True.")

# iii) Does KB entail R -> P?
entails_iii = check_entailment(lambda P, Q, R: (not R) or P)
print(f"\niii) Does KB entail R -> P? {'YES' if entails_iii else 'NO'}")
print(f"    Reasoning: In model (P=False, Q=False, R=True), R -> P is False.")

# iv) Does KB entail Q -> R?
entails_iv = check_entailment(lambda P, Q, R: (not Q) or R)
print(f"\niv) Does KB entail Q -> R? {'YES' if entails_iv else 'NO'}")
print(f"    Reasoning: In all models where KB is True, Q is False, making Q -> R True.")