from nodes import AssignmentNode, BinaryNode, Expr, IfNode, LoopNode, Stmt, UnaryNode, is_variable
from primitives import TokType, Token

PRECEDENCE = {
    TokType.LPAREN: 0,
    TokType.RPAREN: 0,
    TokType.PLUS: 1,
    TokType.MINUS: 1,
    TokType.STAR: 2,
    TokType.SLASH: 2,
    TokType.UNARY_MINUS: 3,
}

BINARY_OPERATORS = {TokType.PLUS, TokType.MINUS, TokType.STAR, TokType.SLASH}
VALUE_TOKENS = {TokType.NUMBER, TokType.IDENT}


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def has_tokens(self) -> bool:
        return self.pos < len(self.tokens)

    def peek(self, offset: int = 0) -> Token | None:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def take(self) -> Token:
        if not self.has_tokens():
            raise SyntaxError("Unexpected end of input")
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect_take(self, tok_type: TokType) -> Token:
        tok = self.peek()
        if tok is None:
            raise SyntaxError(f"Expected {tok_type.name}, found EOF")
        if tok.type != tok_type:
            raise SyntaxError(f"Expected {tok_type.name}, got {tok.type.name} ({tok.value!r})")
        return self.take()

    def parse(self) -> list[Stmt]:
        stmts: list[Stmt] = []
        while self.has_tokens():
            stmts.append(self.parse_stmt())
        return stmts

    def parse_condition(self) -> Expr:
        self.expect_take(TokType.LBRACKET)
        expr = self.parse_expression()
        self.expect_take(TokType.RBRACKET)
        return expr

    def parse_body(self) -> list[Stmt]:
        self.expect_take(TokType.LBRACE)
        stmts: list[Stmt] = []
        while (tok := self.peek()) is not None and tok.type != TokType.RBRACE:
            stmts.append(self.parse_stmt())
        self.expect_take(TokType.RBRACE)
        return stmts

    def parse_stmt(self) -> Stmt:
        keyword = self.expect_take(TokType.IDENT).value

        if keyword in {"read", "write"}:
            self.expect_take(TokType.RANGLE)
            operand_tok = self.take()
            if operand_tok.type != TokType.IDENT and not (
                keyword == "write" and operand_tok.type == TokType.NUMBER
            ):
                raise SyntaxError(f"Invalid operand {operand_tok.value} for {keyword}>")
            self.expect_take(TokType.SEMICOLON)
            return UnaryNode(keyword, operand_tok.value)

        if keyword in {"if", "ifnot"}:
            return IfNode(keyword == "ifnot", self.parse_condition(), self.parse_body())

        if keyword in {"while", "whilenot"}:
            return LoopNode(keyword == "whilenot", self.parse_condition(), self.parse_body())

        if self.peek() and self.peek().type == TokType.EQUAL:
            self.take()
            expr = self.parse_expression()
            self.expect_take(TokType.SEMICOLON)
            return AssignmentNode(keyword, expr)

        raise SyntaxError(f"Unexpected token after {keyword!r}: {self.peek()}")

    def parse_expression(self) -> Expr:
        operators: list[Token] = []
        operands: list[Expr] = []

        def pop_operand() -> Expr:
            if not operands:
                raise SyntaxError("Missing operand in expression")
            return operands.pop()

        def negate(expr: Expr) -> Expr:
            if isinstance(expr, str) and not is_variable(expr):
                return expr[1:] if expr.startswith("-") else f"-{expr}"
            return BinaryNode("0", expr, TokType.MINUS)

        def apply_operator() -> None:
            op_tok = operators.pop()
            if op_tok.type == TokType.UNARY_MINUS:
                operands.append(negate(pop_operand()))
                return
            right = pop_operand()
            left = pop_operand()
            operands.append(BinaryNode(left, right, op_tok.type))

        while (tok := self.peek()) is not None:
            if tok.type in VALUE_TOKENS:
                operands.append(self.take().value)
            elif tok.type in {TokType.UNARY_MINUS, TokType.LPAREN}:
                operators.append(self.take())
            elif tok.type == TokType.RPAREN:
                self.take()
                while operators and operators[-1].type != TokType.LPAREN:
                    apply_operator()
                if not operators:
                    raise SyntaxError("Mismatched parentheses: missing '('")
                operators.pop()
            elif tok.type in BINARY_OPERATORS:
                prec = PRECEDENCE[tok.type]
                while (
                    operators
                    and operators[-1].type != TokType.LPAREN
                    and PRECEDENCE[operators[-1].type] >= prec
                ):
                    apply_operator()
                operators.append(self.take())
            else:
                break

        while operators:
            if operators[-1].type == TokType.LPAREN:
                raise SyntaxError("Mismatched parentheses: missing ')'")
            apply_operator()

        if len(operands) != 1:
            raise SyntaxError("Invalid expression: leftover operands")
        return operands[0]
