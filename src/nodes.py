from dataclasses import dataclass

from primitives import TokType

OP_SYMBOLS = {
    TokType.PLUS: "+",
    TokType.MINUS: "-",
    TokType.STAR: "*",
    TokType.SLASH: "/",
}


@dataclass(frozen=True)
class BinaryNode:
    left: "Expr"
    right: "Expr"
    op: TokType

    def __str__(self) -> str:
        return f"({self.left} {OP_SYMBOLS[self.op]} {self.right})"


@dataclass
class AssignmentNode:
    name: str
    value: "Expr"

    def __str__(self) -> str:
        return f"{self.name} = {self.value}"


@dataclass
class UnaryNode:
    op: str
    operand: str

    def __str__(self) -> str:
        return f"{self.op}> {self.operand}"


@dataclass
class IfNode:
    inverted: bool
    condition: "Expr"
    body: list["Stmt"]

    def __str__(self) -> str:
        keyword = "ifnot" if self.inverted else "if"
        body = "; ".join(str(s) for s in self.body)
        return f"{keyword} [{self.condition}] {{ {body} }}"


@dataclass
class LoopNode:
    inverted: bool
    condition: "Expr"
    body: list["Stmt"]

    def __str__(self) -> str:
        keyword = "whilenot" if self.inverted else "while"
        body = "; ".join(str(s) for s in self.body)
        return f"{keyword} [{self.condition}] {{ {body} }}"


Expr = BinaryNode | str
Stmt = AssignmentNode | UnaryNode | IfNode | LoopNode


def is_variable(atom: str) -> bool:
    return len(atom) > 0 and (atom[0].isalpha() or atom[0] == "_")


def get_variables(node: Expr) -> set[str]:
    if isinstance(node, BinaryNode):
        return get_variables(node.left) | get_variables(node.right)
    if isinstance(node, str) and is_variable(node):
        return {node}
    return set()
