# tokens.py - Definición de tokens para Pseudo-C

from enum import Enum, auto

class TokenType(Enum):
    # Palabras reservadas
    PROGRAM  = auto()
    INT      = auto()
    CHAR     = auto()
    FLOAT    = auto()
    IF       = auto()
    ELSE     = auto()
    WHILE    = auto()
    DO       = auto()
    FOR      = auto()
    RETURN   = auto()
    SWITCH   = auto()
    CASE     = auto()
    DEFAULT  = auto()
    PRINT    = auto()
    INPUT    = auto()

    # Literales / constantes
    ID           = auto()
    INT_CONST    = auto()
    HEX_CONST    = auto()
    FLOAT_CONST  = auto()
    CHAR_CONST   = auto()
    STRING_CONST = auto()

    # Operadores relacionales
    EQ  = auto()   # ==
    NEQ = auto()   # !=
    LT  = auto()   # <
    LE  = auto()   # <=
    GT  = auto()   # >
    GE  = auto()   # >=

    # Operadores aritméticos
    PLUS   = auto()   # +
    MINUS  = auto()   # -
    TIMES  = auto()   # *
    DIVIDE = auto()   # /
    MOD    = auto()   # %

    # Operadores lógicos
    OR  = auto()   # ||
    AND = auto()   # &&
    NOT = auto()   # !

    # Asignación
    ASSIGN = auto()   # =

    # Delimitadores
    LPAREN    = auto()   # (
    RPAREN    = auto()   # )
    LBRACKET  = auto()   # [
    RBRACKET  = auto()   # ]
    LBRACE    = auto()   # {
    RBRACE    = auto()   # }
    SEMICOLON = auto()   # ;
    COMMA     = auto()   # ,
    COLON     = auto()   # :

    # Especiales
    EOF   = auto()
    ERROR = auto()


KEYWORDS = {
    'program': TokenType.PROGRAM,
    'int':     TokenType.INT,
    'char':    TokenType.CHAR,
    'float':   TokenType.FLOAT,
    'if':      TokenType.IF,
    'else':    TokenType.ELSE,
    'while':   TokenType.WHILE,
    'do':      TokenType.DO,
    'for':     TokenType.FOR,
    'return':  TokenType.RETURN,
    'switch':  TokenType.SWITCH,
    'case':    TokenType.CASE,
    'default': TokenType.DEFAULT,
    'print':   TokenType.PRINT,
    'input':   TokenType.INPUT,
}


class Token:
    def __init__(self, type: TokenType, lexeme: str, line: int, col: int):
        self.type   = type
        self.lexeme = lexeme
        self.line   = line
        self.col    = col

    def __repr__(self):
        return f'Token({self.type.name}, {self.lexeme!r}, L{self.line}:C{self.col})'
