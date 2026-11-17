from parser import AssignmentNode, BinaryNode
from primitives import *


def translate_opcode(operator: TokType):
    return {TokType.plus: "add", TokType.minus: "sub", TokType.star: "mul", TokType.slash: "div"}[operator]


class Instruction:
    def __init__(self, opcode: str, *args):
        self.opcode = opcode
        self.args = [*args]

    def __str__(self):
        return f'{self.opcode} {' '.join(map(str, self.args))}'


class Codegen:
    def __init__(self, code: str, ast: list):
        self.code = code
        self.ast = ast
        self.instructions = []

    def tok_value(self, tok: Token) -> str:
        return self.code[tok.start:tok.end]

    def translate(self):
        while len(self.ast) > 0:
            self.translate_stmt(self.ast.pop(0))

    def translate_expr(self, node, variable):
        if not isinstance(node, BinaryNode):
            raise Exception(f'Expected BinaryNode, got {type(node)}')
        opcode = translate_opcode(node.operator)
        if isinstance(node.left, Token) and isinstance(node.right, Token):
            self.instructions.append(Instruction(opcode, node.left, node.right, variable))
            return
        self.translate_expr(node.left, variable)
        self.translate_expr(node.right, variable)

    def translate_assignment(self, node) -> list[Instruction]:
        res = node.ident
        return self.translate_expr(node.value, res)

    def translate_stmt(self, node) -> Instruction:
        if isinstance(node, AssignmentNode):
            return self.translate_assignment()
