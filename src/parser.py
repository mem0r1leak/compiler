import operator
from functools import reduce

from primitives import Token, TokType


def get_precedence(tok: Token):
    match tok.type:
        case TokType.minus | TokType.plus:
            return 1
        case TokType.star | TokType.slash:
            return 2
        case TokType.lparanthesis | TokType.rparanthesis:
            return 0
        case TokType.unary_minus:
            return 3
    raise Exception(f'Unexpected token: {tok}')


def is_operator(tok: Token):
    return tok.type in {TokType.plus, TokType.minus, TokType.star, TokType.slash}


def is_value(tok: Token):
    return tok.type == TokType.number or tok.type == TokType.ident


def is_expression(tok: Token):
    return is_operator(tok) or is_value(tok) or tok.type in {
        TokType.lparanthesis,
        TokType.rparanthesis}


class BinaryNode:
    def __init__(self, right, left, op):
        self.right = right
        self.left = left
        self.operator = op

    def __str__(self):
        return f'Bin({self.left} {self.operator} {self.right})'

    def __hash__(self) -> int:
        return hash(self.left) + hash(self.operator) + hash(self.right)


class AssignmentNode:
    def __init__(self, ident: Token, value: Token):
        self.ident = ident
        self.value = value

    def __hash__(self) -> int:
        return hash(self.ident) + hash(self.value)


class LoopNode:
    def __init__(self, inverted: bool, condition: BinaryNode, body: list[BinaryNode]):
        self.inverted = inverted
        self.condition = condition
        self.body = body

    def __hash__(self) -> int:
        return hash(self.inverted) + hash(self.condition) + reduce(operator.add, map(hash, self.body))


class IfNode:
    def __init__(self, inverted: bool, condition: BinaryNode, body: list[BinaryNode]):
        self.condition = condition
        self.inverted = inverted
        self.body = body

    def __hash__(self) -> int:
        return hash(self.condition) + hash(self.inverted) + reduce(operator.add, map(hash, self.body))


class UnaryNode:
    def __init__(self, operator: Token, operand: Token):
        self.operator = operator
        self.operand = operand

    def __hash__(self) -> int:
        return hash(self.operator) + hash(self.operand)


class Parser:
    def __init__(self, tokens: list[Token], code: str):
        self.tokens = tokens
        self.pos = 0
        self.code = code

    def peek(self, offset: int = 0) -> Token:
        return self.tokens[self.pos + offset]

    def has_tokens(self):
        return self.pos < len(self.tokens)

    def take(self) -> Token:
        val = self.peek()
        self.pos += 1
        return val

    def tok_value(self, tok: Token) -> str:
        return self.code[tok.start:tok.end]

    def expect(self, tok_type: TokType):
        if self.peek().type != tok_type:
            raise Exception(f'Expected {tok_type}, got {self.peek().type}')

    def expect_take(self, tok_type: TokType):
        if self.peek().type != tok_type:
            raise Exception(f'Expected {tok_type}, got {self.peek().type}')
        self.take()

    def parse_condition(self):
        self.expect_take(TokType.lsquare_brace)
        expr = self.parse_expression()
        self.expect_take(TokType.rsquare_brace)
        return expr

    def parse_body(self):
        self.expect_take(TokType.lcurly_brace)
        stmts = []
        while self.peek().type != TokType.rcurly_brace:
            stmts.append(self.parse_stmt())
        self.expect_take(TokType.rcurly_brace)
        return stmts

    def parse_loop(self, ident: Token):
        cond = self.parse_condition()
        body = self.parse_body()
        return LoopNode(self.tok_value(ident) == "whilenot", cond, body)

    def parse_if(self, ident: Token):
        cond = self.parse_condition()
        body = self.parse_body()
        return IfNode(self.tok_value(ident) == "ifnot", cond, body)

    def parse_stmt(self):
        self.expect(TokType.ident)
        tok = self.take()
        tok_value = self.tok_value(tok)
        if tok_value in {'write', 'read'}:
            self.expect_take(TokType.rangle_brace)
            literal = self.take()
            self.expect_take(TokType.semicolon)
            return UnaryNode(tok, literal)
        elif tok_value == 'if' or tok_value == 'ifnot':
            return self.parse_if(tok)
        elif tok_value == 'while' or tok_value == 'whilenot':
            return self.parse_loop(tok)
        elif self.take().type == TokType.equal:
            expr = self.parse_expression()
            self.expect_take(TokType.semicolon)
            return AssignmentNode(tok, expr)
        else:
            raise Exception("Expected keyword, got " + str(self.take().type))

    def parse(self):
        nodes = []
        while self.has_tokens():
            node = self.parse_stmt()
            nodes.append(node)
        return nodes

    def parse_expression(self):
        operators = []
        operands = []

        def negate(s):
            return s[1:] if s.startswith("-") else "-" + s

        def pop_operand():
            if not operands:
                raise Exception("Syntax error: missing operand")
            return operands.pop()

        def apply_operator():
            op_tok = operators.pop()

            if op_tok.type == TokType.unary_minus:
                operands.append(negate(pop_operand()))
                return

            right = pop_operand()
            left = pop_operand()
            operands.append(BinaryNode(right, left, op_tok))

        while self.has_tokens():
            tok = self.peek()

            if is_value(tok):
                operands.append(self.tok_value(self.take()))
            elif tok.type == TokType.unary_minus:
                operators.append(self.take())
            elif tok.type == TokType.lparanthesis:
                operators.append(self.take())
            elif tok.type == TokType.rparanthesis:
                self.take()
                while operators and operators[-1].type != TokType.lparanthesis:
                    apply_operator()
                if not operators:
                    raise Exception("Mismatched parentheses: missing '('")
                operators.pop()
            elif is_operator(tok):
                prec = get_precedence(tok)
                while (operators
                       and operators[-1].type != TokType.lparanthesis
                       and get_precedence(operators[-1]) >= prec):
                    apply_operator()
                operators.append(self.take())
            else:
                break

        while operators:
            if len(operators) == 1:
                break
            if operators[-1].type == TokType.lparanthesis:
                raise Exception("Mismatched parentheses: missing ')'")
            apply_operator()
        apply_operator()

        return pop_operand()
