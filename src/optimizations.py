from itertools import count

from nodes import (
    AssignmentNode,
    BinaryNode,
    Expr,
    IfNode,
    LoopNode,
    Stmt,
    UnaryNode,
    get_variables,
)


def expr_height(node: Expr) -> int:
    if not isinstance(node, BinaryNode):
        return 0
    return 1 + max(expr_height(node.left), expr_height(node.right))


def collect_binary_nodes(node: Expr, out: list[BinaryNode]) -> None:
    if not isinstance(node, BinaryNode):
        return
    out.append(node)
    collect_binary_nodes(node.left, out)
    collect_binary_nodes(node.right, out)


def replace_expr(node: Expr, target: BinaryNode, replacement: str) -> Expr:
    if node == target:
        return replacement
    if not isinstance(node, BinaryNode):
        return node

    left = replace_expr(node.left, target, replacement)
    right = replace_expr(node.right, target, replacement)
    if left is node.left and right is node.right:
        return node
    return BinaryNode(left, right, node.op)


def stmt_expr(stmt: Stmt) -> Expr | None:
    if isinstance(stmt, AssignmentNode):
        return stmt.value
    if isinstance(stmt, IfNode):
        return stmt.condition
    return None


def replace_stmt_expr(stmt: Stmt, target: BinaryNode, replacement: str) -> None:
    if isinstance(stmt, AssignmentNode):
        stmt.value = replace_expr(stmt.value, target, replacement)
    elif isinstance(stmt, IfNode):
        stmt.condition = replace_expr(stmt.condition, target, replacement)


def get_overwritten_vars(stmt: Stmt) -> set[str]:
    if isinstance(stmt, AssignmentNode):
        return {stmt.name}
    if isinstance(stmt, UnaryNode) and stmt.op == "read":
        return {stmt.operand}
    return set()


def try_add_candidate(
        node: BinaryNode,
        indices: list[int],
        candidates: list[tuple[BinaryNode, list[int]]],
) -> None:
    if len(indices) >= 2:
        candidates.append((node, indices))


def invalidate_overwritten(
        stmt: Stmt,
        active: dict[BinaryNode, list[int]],
        candidates: list[tuple[BinaryNode, list[int]]],
) -> None:
    written = get_overwritten_vars(stmt)
    if not written:
        return
    for node in list(active):
        if len(get_variables(node) & written) > 0:
            try_add_candidate(node, active.pop(node), candidates)


def record_subexprs(
        stmt: Stmt,
        idx: int,
        active: dict[BinaryNode, list[int]],
) -> None:
    expr = stmt_expr(stmt)
    if expr is None:
        return
    subexprs: list[BinaryNode] = []
    collect_binary_nodes(expr, subexprs)
    for node in subexprs:
        active.setdefault(node, []).append(idx)


def pick_best_candidate(
        candidates: list[tuple[BinaryNode, list[int]]],
) -> tuple[BinaryNode, list[int]] | None:
    if not candidates:
        return None
    return max(
        candidates,
        key=lambda item: (expr_height(item[0]), len(item[1]), -item[1][0]),
    )


def find_cse_candidate(block: list[Stmt]) -> tuple[BinaryNode, list[int]] | None:
    active: dict[BinaryNode, list[int]] = {}
    candidates: list[tuple[BinaryNode, list[int]]] = []

    for idx, stmt in enumerate(block):
        invalidate_overwritten(stmt, active, candidates)
        record_subexprs(stmt, idx, active)

    for node, indices in active.items():
        try_add_candidate(node, indices, candidates)

    return pick_best_candidate(candidates)


def cse_straight_run(block: list[Stmt], temp_ids: count) -> list[Stmt]:
    out = list(block)
    while (candidate := find_cse_candidate(out)) is not None:
        target, hit_indices = candidate
        temp_name = f"__000c{next(temp_ids)}"

        for idx in hit_indices:
            replace_stmt_expr(out[idx], target, temp_name)

        out.insert(hit_indices[0], AssignmentNode(temp_name, target))
    return out


def flush_run(block: list[Stmt], result: list[Stmt], temp_ids: count) -> list[Stmt]:
    if block:
        result.extend(cse_straight_run(block, temp_ids))
    return []


def step_stmt(
        stmt: Stmt,
        block: list[Stmt],
        result: list[Stmt],
        temp_ids: count,
) -> list[Stmt]:
    if isinstance(stmt, IfNode):
        stmt.body = eliminate_cse_in_block(stmt.body, temp_ids)
        block.append(stmt)
        return flush_run(block, result, temp_ids)

    if isinstance(stmt, LoopNode):
        block = flush_run(block, result, temp_ids)
        stmt.body = eliminate_cse_in_block(stmt.body, temp_ids)
        result.append(stmt)
        return block

    block.append(stmt)
    return block


def eliminate_cse_in_block(stmts: list[Stmt], temp_ids: count) -> list[Stmt]:
    result: list[Stmt] = []
    run: list[Stmt] = []

    for stmt in stmts:
        run = step_stmt(stmt, run, result, temp_ids)

    flush_run(run, result, temp_ids)
    return result


def eliminate_common_subexprs(stmts: list[Stmt]) -> list[Stmt]:
    return eliminate_cse_in_block(stmts, count())


def optimize(stmts: list[Stmt]) -> list[Stmt]:
    return eliminate_common_subexprs(stmts)
