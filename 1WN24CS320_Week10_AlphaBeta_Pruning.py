from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional
import math


@dataclass
class Node:
    name: str
    is_max: bool
    value: Optional[int] = None
    leaf_value: Optional[int] = None
    children: List[Node] = field(default_factory=list)
    pruned: bool = False
    best_child: Optional[Node] = None


def alpha_beta(
    node: Node,
    alpha: float,
    beta: float,
    pruned_paths: List[str],
    trail: List[str],
) -> int:
    current_trail = trail + [node.name]

    # Leaf node
    if node.leaf_value is not None:
        node.value = node.leaf_value
        return node.leaf_value

    if node.is_max:
        best = -math.inf
        for idx, child in enumerate(node.children):
            val = alpha_beta(child, alpha, beta, pruned_paths, current_trail)
            if val > best:
                best = val
                node.best_child = child
            alpha = max(alpha, best)

            if beta <= alpha:
                # Prune remaining sibling branches
                for skipped in node.children[idx + 1 :]:
                    mark_pruned(skipped, pruned_paths, current_trail)
                break

        node.value = int(best)
        return node.value
    else:
        best = math.inf
        for idx, child in enumerate(node.children):
            val = alpha_beta(child, alpha, beta, pruned_paths, current_trail)
            if val < best:
                best = val
                node.best_child = child
            beta = min(beta, best)

            if beta <= alpha:
                # Prune remaining sibling branches
                for skipped in node.children[idx + 1 :]:
                    mark_pruned(skipped, pruned_paths, current_trail)
                break

        node.value = int(best)
        return node.value


def mark_pruned(node: Node, pruned_paths: List[str], parent_trail: List[str]) -> None:
    node.pruned = True
    path_str = " -> ".join(parent_trail + [node.name])
    if node.leaf_value is not None:
        pruned_paths.append(f"{path_str} (leaf={node.leaf_value})")
    else:
        pruned_paths.append(path_str)
    for child in node.children:
        mark_pruned(child, pruned_paths, parent_trail + [node.name])


def get_optimal_path(root: Node) -> List[str]:
    path = [root.name]
    curr = root
    while curr.best_child is not None:
        curr = curr.best_child
        path.append(curr.name)
    return path


def fmt_val(node: Node) -> str:
    if node.pruned:
        if node.leaf_value is not None:
            return f"{node.leaf_value} [PRUNED]"
        return "PRUNED"
    return str(node.value) if node.value is not None else "?"


def print_final_tree(root: Node) -> None:
    # Unpack nodes for clean structured display matching the image layout
    # Root -> [MIN_L, MIN_R] -> [[MAX_LL, MAX_LR], [MAX_RL, MAX_RR]]
    min_l, min_r = root.children
    max_ll, max_lr = min_l.children
    max_rl, max_rr = min_r.children

    l1, l2 = max_ll.children
    l3, l4 = max_lr.children
    l5, l6 = max_rl.children
    l7, l8 = max_rr.children

    print("=== FINAL EVALUATED TREE ===")
    print(f"                        [MAX Root: {fmt_val(root)}]")
    print("                         /                  \\")
    print("                        /                    \\")
    print(f"            (MIN L: {fmt_val(min_l)})                (MIN R: {fmt_val(min_r)})")
    print("              /        \\                  /        \\")
    print(f"     [MAX LL: {fmt_val(max_ll)}]  [MAX LR: {fmt_val(max_lr)}]    [MAX RL: {fmt_val(max_rl)}]  [MAX RR: {fmt_val(max_rr)}]")
    print("        /    \\          /    \\            /    \\          /    \\")
    print(
        f"     ({fmt_val(l1)})  ({fmt_val(l2)})   ({fmt_val(l3)})  ({fmt_val(l4)})"
        f"     ({fmt_val(l5)})  ({fmt_val(l6)})   ({fmt_val(l7)})  ({fmt_val(l8)})"
    )


def build_tree_from_image() -> Node:
    leaf_values = [10, 9, 14, 18, 5, 4, 50, 3]
    leaves = [
        Node(name=f"L{i+1}({v})", is_max=False, leaf_value=v)
        for i, v in enumerate(leaf_values)
    ]

    max_ll = Node("MAX_LL", is_max=True, children=[leaves[0], leaves[1]])
    max_lr = Node("MAX_LR", is_max=True, children=[leaves[2], leaves[3]])
    max_rl = Node("MAX_RL", is_max=True, children=[leaves[4], leaves[5]])
    max_rr = Node("MAX_RR", is_max=True, children=[leaves[6], leaves[7]])

    min_l = Node("MIN_L", is_max=False, children=[max_ll, max_lr])
    min_r = Node("MIN_R", is_max=False, children=[max_rl, max_rr])

    return Node("ROOT", is_max=True, children=[min_l, min_r])


if __name__ == "__main__":
    root = build_tree_from_image()
    pruned_paths: List[str] = []

    root_value = alpha_beta(root, -math.inf, math.inf, pruned_paths, [])
    best_path = get_optimal_path(root)

    print_final_tree(root)
    print("\n=== SUMMARY ===")
    print(f"Root Node Value (MAX): {root_value}")
    print(f"Optimal Path to Root:  {' -> '.join(best_path)}")
    print("Pruned / Cutoff Paths:")
    if pruned_paths:
        for p in pruned_paths:
            print(f"  - {p}")
    else:
        print("  - None")