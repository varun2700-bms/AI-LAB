from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
import itertools


# =====================================================================
# FOL AST Data Structures
# =====================================================================

class Formula:
    pass


@dataclass(frozen=True)
class Term:
    name: str
    args: Tuple[Term, ...] = ()
    is_var: bool = False

    def __str__(self) -> str:
        if not self.args:
            return self.name
        return f"{self.name}({', '.join(str(a) for a in self.args)})"


@dataclass(frozen=True)
class Atom(Formula):
    predicate: str
    args: Tuple[Term, ...]

    def __str__(self) -> str:
        if not self.args:
            return self.predicate
        return f"{self.predicate}({', '.join(str(a) for a in self.args)})"


@dataclass(frozen=True)
class Not(Formula):
    child: Formula

    def __str__(self) -> str:
        if isinstance(self.child, (And, Or, Implies, Iff)):
            return f"¬({self.child})"
        return f"¬{self.child}"


@dataclass(frozen=True)
class And(Formula):
    left: Formula
    right: Formula

    def __str__(self) -> str:
        return f"({self.left} ∧ {self.right})"


@dataclass(frozen=True)
class Or(Formula):
    left: Formula
    right: Formula

    def __str__(self) -> str:
        return f"({self.left} ∨ {self.right})"


@dataclass(frozen=True)
class Implies(Formula):
    left: Formula
    right: Formula

    def __str__(self) -> str:
        return f"({self.left} → {self.right})"


@dataclass(frozen=True)
class Iff(Formula):
    left: Formula
    right: Formula

    def __str__(self) -> str:
        return f"({self.left} ↔ {self.right})"


@dataclass(frozen=True)
class ForAll(Formula):
    var: Term
    body: Formula

    def __str__(self) -> str:
        return f"∀{self.var}. {self.body}"


@dataclass(frozen=True)
class Exists(Formula):
    var: Term
    body: Formula

    def __str__(self) -> str:
        return f"∃{self.var}. {self.body}"


def Var(name: str) -> Term:
    return Term(name=name, is_var=True)


def Const(name: str) -> Term:
    return Term(name=name, is_var=False)


def Pred(name: str, *args: Term) -> Atom:
    return Atom(predicate=name, args=args)


# =====================================================================
# CNF Converter
# =====================================================================

class CNFConverter:
    def __init__(self) -> None:
        self._var_counter = itertools.count(1)
        self._skolem_counter = itertools.count(1)

    def _fresh_var(self, prefix: str = "v") -> Term:
        return Term(name=f"{prefix}{next(self._var_counter)}", is_var=True)

    def _fresh_skolem(self, univ_vars: List[Term]) -> Term:
        idx = next(self._skolem_counter)
        if not univ_vars:
            return Term(name=f"SK_{idx}", is_var=False)
        return Term(name=f"f_{idx}", args=tuple(univ_vars), is_var=False)

    def _subst_term(self, term: Term, sub: Dict[str, Term]) -> Term:
        if term.is_var:
            return sub.get(term.name, term)
        if not term.args:
            return term
        return Term(
            name=term.name,
            args=tuple(self._subst_term(a, sub) for a in term.args),
            is_var=False,
        )

    def _subst_formula(self, f: Formula, sub: Dict[str, Term]) -> Formula:
        if isinstance(f, Atom):
            return Atom(f.predicate, tuple(self._subst_term(a, sub) for a in f.args))
        if isinstance(f, Not):
            return Not(self._subst_formula(f.child, sub))
        if isinstance(f, And):
            return And(self._subst_formula(f.left, sub), self._subst_formula(f.right, sub))
        if isinstance(f, Or):
            return Or(self._subst_formula(f.left, sub), self._subst_formula(f.right, sub))
        if isinstance(f, Implies):
            return Implies(self._subst_formula(f.left, sub), self._subst_formula(f.right, sub))
        if isinstance(f, Iff):
            return Iff(self._subst_formula(f.left, sub), self._subst_formula(f.right, sub))
        if isinstance(f, ForAll):
            new_sub = {k: v for k, v in sub.items() if k != f.var.name}
            return ForAll(f.var, self._subst_formula(f.body, new_sub))
        if isinstance(f, Exists):
            new_sub = {k: v for k, v in sub.items() if k != f.var.name}
            return Exists(f.var, self._subst_formula(f.body, new_sub))
        raise TypeError(f"Unsupported formula: {f}")

    def eliminate_implications(self, f: Formula) -> Formula:
        if isinstance(f, Atom):
            return f
        if isinstance(f, Not):
            return Not(self.eliminate_implications(f.child))
        if isinstance(f, And):
            return And(self.eliminate_implications(f.left), self.eliminate_implications(f.right))
        if isinstance(f, Or):
            return Or(self.eliminate_implications(f.left), self.eliminate_implications(f.right))
        if isinstance(f, Implies):
            return Or(Not(self.eliminate_implications(f.left)), self.eliminate_implications(f.right))
        if isinstance(f, Iff):
            a = self.eliminate_implications(f.left)
            b = self.eliminate_implications(f.right)
            return And(Or(Not(a), b), Or(Not(b), a))
        if isinstance(f, ForAll):
            return ForAll(f.var, self.eliminate_implications(f.body))
        if isinstance(f, Exists):
            return Exists(f.var, self.eliminate_implications(f.body))
        raise TypeError(f"Unsupported formula: {f}")

    def move_not_inward(self, f: Formula) -> Formula:
        if isinstance(f, Atom):
            return f
        if isinstance(f, Not):
            c = f.child
            if isinstance(c, Not):
                return self.move_not_inward(c.child)
            if isinstance(c, And):
                return Or(self.move_not_inward(Not(c.left)), self.move_not_inward(Not(c.right)))
            if isinstance(c, Or):
                return And(self.move_not_inward(Not(c.left)), self.move_not_inward(Not(c.right)))
            if isinstance(c, ForAll):
                return Exists(c.var, self.move_not_inward(Not(c.body)))
            if isinstance(c, Exists):
                return ForAll(c.var, self.move_not_inward(Not(c.body)))
            return f
        if isinstance(f, And):
            return And(self.move_not_inward(f.left), self.move_not_inward(f.right))
        if isinstance(f, Or):
            return Or(self.move_not_inward(f.left), self.move_not_inward(f.right))
        if isinstance(f, ForAll):
            return ForAll(f.var, self.move_not_inward(f.body))
        if isinstance(f, Exists):
            return Exists(f.var, self.move_not_inward(f.body))
        raise TypeError(f"Unsupported formula: {f}")

    def standardize_variables(self, f: Formula, sub: Optional[Dict[str, Term]] = None) -> Formula:
        if sub is None:
            sub = {}
        if isinstance(f, Atom):
            return Atom(f.predicate, tuple(self._subst_term(a, sub) for a in f.args))
        if isinstance(f, Not):
            return Not(self.standardize_variables(f.child, sub))
        if isinstance(f, And):
            return And(self.standardize_variables(f.left, sub), self.standardize_variables(f.right, sub))
        if isinstance(f, Or):
            return Or(self.standardize_variables(f.left, sub), self.standardize_variables(f.right, sub))
        if isinstance(f, ForAll):
            new_v = self._fresh_var(f.var.name)
            new_sub = {**sub, f.var.name: new_v}
            return ForAll(new_v, self.standardize_variables(f.body, new_sub))
        if isinstance(f, Exists):
            new_v = self._fresh_var(f.var.name)
            new_sub = {**sub, f.var.name: new_v}
            return Exists(new_v, self.standardize_variables(f.body, new_sub))
        raise TypeError(f"Unsupported formula: {f}")

    def skolemize_and_drop_forall(self, f: Formula, univ_vars: List[Term]) -> Formula:
        if isinstance(f, Atom):
            return f
        if isinstance(f, Not):
            return Not(self.skolemize_and_drop_forall(f.child, univ_vars))
        if isinstance(f, And):
            return And(
                self.skolemize_and_drop_forall(f.left, univ_vars),
                self.skolemize_and_drop_forall(f.right, univ_vars),
            )
        if isinstance(f, Or):
            return Or(
                self.skolemize_and_drop_forall(f.left, univ_vars),
                self.skolemize_and_drop_forall(f.right, univ_vars),
            )
        if isinstance(f, ForAll):
            return self.skolemize_and_drop_forall(f.body, univ_vars + [f.var])
        if isinstance(f, Exists):
            sk_term = self._fresh_skolem(univ_vars)
            replaced = self._subst_formula(f.body, {f.var.name: sk_term})
            return self.skolemize_and_drop_forall(replaced, univ_vars)
        raise TypeError(f"Unsupported formula: {f}")

    def distribute_or_over_and(self, f: Formula) -> Formula:
        if isinstance(f, (Atom, Not)):
            return f
        if isinstance(f, And):
            return And(self.distribute_or_over_and(f.left), self.distribute_or_over_and(f.right))
        if isinstance(f, Or):
            left = self.distribute_or_over_and(f.left)
            right = self.distribute_or_over_and(f.right)
            if isinstance(left, And):
                return self.distribute_or_over_and(And(Or(left.left, right), Or(left.right, right)))
            if isinstance(right, And):
                return self.distribute_or_over_and(And(Or(left, right.left), Or(left, right.right)))
            return Or(left, right)
        raise TypeError(f"Unsupported formula: {f}")

    def to_cnf(self, f: Formula) -> Formula:
        f = self.eliminate_implications(f)
        f = self.move_not_inward(f)
        f = self.standardize_variables(f)
        f = self.skolemize_and_drop_forall(f, [])
        f = self.distribute_or_over_and(f)
        return f


# =====================================================================
# Clauses, Unification, and Resolution
# =====================================================================

@dataclass(frozen=True)
class Literal:
    atom: Atom
    negated: bool = False

    def __str__(self) -> str:
        return f"¬{self.atom}" if self.negated else str(self.atom)


@dataclass(frozen=True)
class Clause:
    literals: Tuple[Literal, ...]
    parents: Tuple[Optional[Clause], Optional[Clause]] = (None, None)
    substitution: str = ""

    def is_empty(self) -> bool:
        return len(self.literals) == 0

    def __str__(self) -> str:
        if not self.literals:
            return "□ (Empty Clause)"
        return " ∨ ".join(str(lit) for lit in self.literals)


def extract_clauses(cnf: Formula) -> List[Clause]:
    conjuncts: List[Formula] = []

    def split_and(node: Formula) -> None:
        if isinstance(node, And):
            split_and(node.left)
            split_and(node.right)
        else:
            conjuncts.append(node)

    def split_or(node: Formula) -> List[Literal]:
        if isinstance(node, Or):
            return split_or(node.left) + split_or(node.right)
        if isinstance(node, Atom):
            return [Literal(atom=node, negated=False)]
        if isinstance(node, Not) and isinstance(node.child, Atom):
            return [Literal(atom=node.child, negated=True)]
        raise ValueError(f"Formula is not in CNF literal form: {node}")

    split_and(cnf)
    return [Clause(literals=tuple(dict.fromkeys(split_or(c)))) for c in conjuncts]


def apply_subst_term(term: Term, subst: Dict[str, Term]) -> Term:
    if term.is_var:
        return apply_subst_term(subst[term.name], subst) if term.name in subst else term
    if not term.args:
        return term
    return Term(name=term.name, args=tuple(apply_subst_term(a, subst) for a in term.args), is_var=False)


def apply_subst_literal(lit: Literal, subst: Dict[str, Term]) -> Literal:
    return Literal(atom=Atom(lit.atom.predicate, tuple(apply_subst_term(a, subst) for a in lit.atom.args)), negated=lit.negated)


def occurs_check(var_name: str, term: Term, subst: Dict[str, Term]) -> bool:
    term = apply_subst_term(term, subst)
    if term.is_var:
        return term.name == var_name
    return any(occurs_check(var_name, arg, subst) for arg in term.args)


def unify_terms(t1: Term, t2: Term, subst: Dict[str, Term]) -> Optional[Dict[str, Term]]:
    t1 = apply_subst_term(t1, subst)
    t2 = apply_subst_term(t2, subst)
    if t1 == t2:
        return subst
    if t1.is_var:
        if occurs_check(t1.name, t2, subst):
            return None
        return {**subst, t1.name: t2}
    if t2.is_var:
        if occurs_check(t2.name, t1, subst):
            return None
        return {**subst, t2.name: t1}
    if t1.name != t2.name or len(t1.args) != len(t2.args):
        return None
    for a1, a2 in zip(t1.args, t2.args):
        subst = unify_terms(a1, a2, subst)
        if subst is None:
            return None
    return subst


def unify_atoms(a1: Atom, a2: Atom) -> Optional[Dict[str, Term]]:
    if a1.predicate != a2.predicate or len(a1.args) != len(a2.args):
        return None
    subst: Optional[Dict[str, Term]] = {}
    for t1, t2 in zip(a1.args, a2.args):
        assert subst is not None
        subst = unify_terms(t1, t2, subst)
        if subst is None:
            return None
    return subst


def resolve_clauses(c1: Clause, c2: Clause) -> List[Clause]:
    resolvents: List[Clause] = []
    for i, l1 in enumerate(c1.literals):
        for j, l2 in enumerate(c2.literals):
            if l1.negated != l2.negated and l1.atom.predicate == l2.atom.predicate:
                theta = unify_atoms(l1.atom, l2.atom)
                if theta is not None:
                    rem1 = [apply_subst_literal(lit, theta) for idx, lit in enumerate(c1.literals) if idx != i]
                    rem2 = [apply_subst_literal(lit, theta) for idx, lit in enumerate(c2.literals) if idx != j]
                    combined = tuple(dict.fromkeys(rem1 + rem2))
                    if any(
                        a.atom == b.atom and a.negated != b.negated
                        for idx_a, a in enumerate(combined)
                        for b in combined[idx_a + 1 :]
                    ):
                        continue
                    sub_str = ", ".join(f"{val}/{var}" for var, val in theta.items())
                    resolvents.append(
                        Clause(
                            literals=combined,
                            parents=(c1, c2),
                            substitution=f"{{{sub_str}}}" if sub_str else "{}",
                        )
                    )
    return resolvents


def prove_by_resolution(premises: List[Tuple[str, Formula]], query: Formula, max_steps: int = 200) -> Optional[Clause]:
    converter = CNFConverter()
    clauses: List[Clause] = []

    print("=== STEP 1: CONVERTING PREMISES TO CNF ===")
    for label, stmt in premises:
        cnf = converter.to_cnf(stmt)
        extracted = extract_clauses(cnf)
        print(f"[{label}] {stmt}")
        print(f"    CNF: {cnf}  -->  Clauses: {[str(c) for c in extracted]}")
        clauses.extend(extracted)

    neg_query_cnf = converter.to_cnf(Not(query))
    clauses.extend(extract_clauses(neg_query_cnf))

    seen_sets: Set[frozenset[Literal]] = {frozenset(c.literals) for c in clauses}
    steps = 0

    while steps < max_steps:
        new_clauses: List[Clause] = []
        n = len(clauses)
        for i in range(n):
            for j in range(i + 1, n):
                for res in resolve_clauses(clauses[i], clauses[j]):
                    steps += 1
                    if res.is_empty():
                        return res
                    lit_set = frozenset(res.literals)
                    if lit_set not in seen_sets:
                        seen_sets.add(lit_set)
                        new_clauses.append(res)
        if not new_clauses:
            return None
        clauses.extend(new_clauses)

    return None


def print_proof_tree(clause: Clause, indent: str = "") -> None:
    label = f" [{clause.substitution}]" if clause.substitution else ""
    print(f"{indent}- {clause}{label}")
    p1, p2 = clause.parents
    if p1 is not None:
        print_proof_tree(p1, indent + "    ")
    if p2 is not None:
        print_proof_tree(p2, indent + "    ")


if __name__ == "__main__":
    food = lambda t: Pred("food", t)
    likes = lambda a, b: Pred("likes", a, b)
    eats = lambda a, b: Pred("eats", a, b)
    alive = lambda t: Pred("alive", t)
    killed = lambda t: Pred("killed", t)

    John = Const("John")
    Apple = Const("Apple")
    vegetables = Const("vegetables")
    Anil = Const("Anil")
    Peanuts = Const("Peanuts")
    Harry = Const("Harry")

    x = Var("x")
    y = Var("y")

    premises: List[Tuple[str, Formula]] = [
        ("a", ForAll(x, Implies(food(x), likes(John, x)))),
        ("b", And(food(Apple), food(vegetables))),
        ("c", ForAll(x, ForAll(y, Implies(And(eats(x, y), Not(killed(x))), food(y))))),
        ("d", And(eats(Anil, Peanuts), alive(Anil))),
        ("e", ForAll(x, Implies(eats(Anil, x), eats(Harry, x)))),
        ("f", ForAll(x, Implies(alive(x), Not(killed(x))))),
        ("g", ForAll(x, Implies(Not(killed(x)), alive(x)))),
    ]

    query = likes(John, Peanuts)
    empty_clause = prove_by_resolution(premises, query)

    print("\n=== RESULT ===")
    if empty_clause is not None:
        print("PROVED: John likes peanuts!")
        print_proof_tree(empty_clause)
    else:
        print("NOT PROVED.")