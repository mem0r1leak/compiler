from primitives import TokType, Token

SINGLE_CHAR_TOKENS = {
    "(": TokType.LPAREN,
    ")": TokType.RPAREN,
    "[": TokType.LBRACKET,
    "]": TokType.RBRACKET,
    "{": TokType.LBRACE,
    "}": TokType.RBRACE,
    ">": TokType.RANGLE,
    "=": TokType.EQUAL,
    ";": TokType.SEMICOLON,
    "*": TokType.STAR,
    "/": TokType.SLASH,
    "-": TokType.MINUS,
    "+": TokType.PLUS,
}

VALUE_ENDING_TOKENS = {
    TokType.IDENT,
    TokType.NUMBER,
    TokType.RPAREN,
    TokType.RBRACKET,
}

def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    n = len(source)

    while pos < n:
        ch = source[pos]

        if ch.isspace():
            pos += 1
        elif ch.isdigit() or (ch == "." and pos + 1 < n and source[pos + 1].isdigit()):
            start = pos
            while pos < n and (source[pos].isdigit() or source[pos] == "."):
                pos += 1
            lexeme = source[start:pos]
            if lexeme.count(".") > 1:
                raise SyntaxError(f"Invalid number literal {lexeme} at position {start}")
            tokens.append(Token(TokType.NUMBER, lexeme))
        elif ch.isalpha() or ch == "_":
            start = pos
            while pos < n and (source[pos].isalnum() or source[pos] == "_" or source[pos] == '#'):
                pos += 1
            tokens.append(Token(TokType.IDENT, source[start:pos]))
        elif ch in SINGLE_CHAR_TOKENS:
            if ch == "-" and (not tokens or tokens[-1].type not in VALUE_ENDING_TOKENS):
                tok_type = TokType.UNARY_MINUS
            else:
                tok_type = SINGLE_CHAR_TOKENS[ch]
            tokens.append(Token(tok_type, ch))
            pos += 1
        else:
            raise SyntaxError(f"Unexpected character {ch} at position {pos}")

    return tokens
