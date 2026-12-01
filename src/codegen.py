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
from primitives import TokType

OPCODES = {
    TokType.PLUS: "ADD",
    TokType.MINUS: "SUB",
    TokType.STAR: "MUL",
    TokType.SLASH: "DIV",
}


class Instruction:
    def __init__(self, opcode: str, *args):
        self.opcode = opcode
        self.args = list(args)

    def __str__(self) -> str:
        return f"{self.opcode} {' '.join(map(str, self.args))}"


class Codegen:
    def __init__(self, ast: list[Stmt]):
        self.ast = ast
        self.instructions: list[Instruction] = []
        self.var_counter = 0

    def next_temp(self) -> str:
        name = f"__000v{self.var_counter}"
        self.var_counter += 1
        return name

    def translate(self) -> list[Instruction]:
        for stmt in self.ast:
            self.translate_stmt(stmt)
        return self.instructions

    def eval_expr(self, node: Expr) -> str:
        if isinstance(node, str):
            return node
        dest = self.next_temp()
        self.emit_binary(node, dest)
        return dest

    def emit_binary(self, node: BinaryNode, dest: str) -> None:
        left = node.left
        right = node.right

        if isinstance(left, BinaryNode):
            can_reuse_dest = not isinstance(right, BinaryNode) and dest not in get_variables(right)
            left_dest = dest if can_reuse_dest else self.next_temp()
            self.emit_binary(left, left_dest)
            left = left_dest

        if isinstance(right, BinaryNode):
            can_reuse_dest = isinstance(node.left, BinaryNode) or dest not in get_variables(left)
            right_dest = dest if can_reuse_dest else self.next_temp()
            self.emit_binary(right, right_dest)
            right = right_dest

        self.instructions.append(Instruction(OPCODES[node.op], left, right, dest))

    def translate_branch(self, node: IfNode | LoopNode, extra_jump: int = 0) -> None:
        cond = self.eval_expr(node.condition)
        opcode = "GOTOIF" if node.inverted else "GOTOIFNOT"
        jump = Instruction(opcode, cond, 0)
        self.instructions.append(jump)
        for stmt in node.body:
            self.translate_stmt(stmt)
        jump.args[1] = len(self.instructions) + extra_jump

    def translate_loop(self, node: LoopNode) -> None:
        start_pos = len(self.instructions)
        self.translate_branch(node, extra_jump=1)
        self.instructions.append(Instruction("GOTO", start_pos))

    def translate_stmt(self, stmt: Stmt) -> None:
        if isinstance(stmt, AssignmentNode):
            if isinstance(stmt.value, str):
                self.instructions.append(Instruction("COPY", stmt.value, stmt.name))
            else:
                self.emit_binary(stmt.value, stmt.name)
        elif isinstance(stmt, IfNode):
            self.translate_branch(stmt)
        elif isinstance(stmt, LoopNode):
            self.translate_loop(stmt)
        elif isinstance(stmt, UnaryNode):
            self.instructions.append(Instruction(stmt.op.upper(), stmt.operand))
        else:
            raise TypeError(f"Unsupported statement: {type(stmt).__name__}")
