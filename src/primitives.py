from dataclasses import dataclass
import enum


class TokType(enum.Enum):
    IDENT = "IDENT"
    NUMBER = "NUMBER"
    EQUAL = "EQUAL"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    LBRACKET = "LBRACKET"
    RBRACKET = "RBRACKET"
    RANGLE = "RANGLE"
    STAR = "STAR"
    PLUS = "PLUS"
    MINUS = "MINUS"
    UNARY_MINUS = "UNARY_MINUS"
    SLASH = "SLASH"
    SEMICOLON = "SEMICOLON"


@dataclass(frozen=True)
class Token:
    type: TokType
    value: str
