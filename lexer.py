# lexer.py - Analizador Léxico para Pseudo-C

from tokens import Token, TokenType, KEYWORDS


class LexerError(Exception):
    def __init__(self, message, line, col):
        super().__init__(message)
        self.line = line
        self.col  = col


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.col    = 1
        self.tokens = []

    # --helpers
    def _current(self):
        if self.pos < len(self.source):
            return self.source[self.pos]
        return '\0'

    def _peek(self, offset=1):
        p = self.pos + offset
        if p < len(self.source):
            return self.source[p]
        return '\0'

    def _advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.col   = 1
        else:
            self.col += 1
        return ch

    def _skip_whitespace(self):
        while self.pos < len(self.source) and self._current() in ' \t\r\n':
            self._advance()

    def _skip_comment(self):
        """Salta comentarios /* ... */ (anidados) y // ..."""
        if self._current() == '/' and self._peek() == '/':
            while self.pos < len(self.source) and self._current() != '\n':
                self._advance()
            return True

        if self._current() == '/' and self._peek() == '*':
            start_line = self.line
            start_col  = self.col
            self._advance()   # /
            self._advance()   # *
            depth = 1
            while self.pos < len(self.source) and depth > 0:
                if self._current() == '/' and self._peek() == '*':
                    self._advance()
                    self._advance()
                    depth += 1
                elif self._current() == '*' and self._peek() == '/':
                    self._advance()
                    self._advance()
                    depth -= 1
                else:
                    self._advance()
            if depth != 0:
                raise LexerError("Comentario sin cerrar", start_line, start_col)
            return True

        return False

    def _skip_ws_and_comments(self):
        while True:
            self._skip_whitespace()
            if not self._skip_comment():
                break

    # ---- scanners
    def _read_identifier(self):
        line, col = self.line, self.col
        buf = []
        while self.pos < len(self.source) and (self._current().isalnum() or self._current() == '_'):
            buf.append(self._advance())
        lexeme = ''.join(buf)
        if len(lexeme) > 80:
            raise LexerError(f"Identificador demasiado largo (max 80): '{lexeme[:20]}...'", line, col)
        ttype = KEYWORDS.get(lexeme, TokenType.ID)
        return Token(ttype, lexeme, line, col)

    def _read_number(self):
        line, col = self.line, self.col
        buf = []

        # Hexadecimal: 0x...
        if self._current() == '0' and self._peek() in ('x', 'X'):
            buf.append(self._advance())   # 0
            buf.append(self._advance())   # x / X
            if not (self._current() in '0123456789abcdefABCDEF'):
                raise LexerError("Constante hexadecimal inválida", line, col)
            while self._current() in '0123456789abcdefABCDEF':
                buf.append(self._advance())
            return Token(TokenType.HEX_CONST, ''.join(buf), line, col)

        # Decimal / Real
        while self._current().isdigit():
            buf.append(self._advance())

        is_float = False

        # Fracción opcional
        if self._current() == '.' and self._peek().isdigit():
            is_float = True
            buf.append(self._advance())   # .
            while self._current().isdigit():
                buf.append(self._advance())

        # Exponente opcional: E(+|-)digits
        if self._current() in ('E', 'e'):
            is_float = True
            buf.append(self._advance())   # E
            if self._current() in ('+', '-'):
                buf.append(self._advance())
            if not self._current().isdigit():
                raise LexerError("Exponente inválido en constante real", line, col)
            while self._current().isdigit():
                buf.append(self._advance())

        ttype = TokenType.FLOAT_CONST if is_float else TokenType.INT_CONST
        return Token(ttype, ''.join(buf), line, col)

    def _read_char_const(self):
        line, col = self.line, self.col
        self._advance()   # '
        if self._current() == '\\':
            ch = self._advance() + self._advance()
        else:
            ch = self._advance()
        if self._current() != "'":
            raise LexerError("Constante char sin cerrar", line, col)
        self._advance()   # '
        return Token(TokenType.CHAR_CONST, ch, line, col)

    def _read_string(self):
        line, col = self.line, self.col
        self._advance()   # "
        buf = []
        while self.pos < len(self.source) and self._current() != '"':
            if self._current() == '\n':
                raise LexerError("String sin cerrar (salto de línea no permitido)", line, col)
            buf.append(self._advance())
        if self._current() != '"':
            raise LexerError("String sin cerrar", line, col)
        self._advance()   # "
        return Token(TokenType.STRING_CONST, ''.join(buf), line, col)

    # -- tokenize
    def tokenize(self):
        self._skip_ws_and_comments()

        while self.pos < len(self.source):
            line, col = self.line, self.col
            ch = self._current()

            # Identificadores / palabras reservadas
            if ch.isalpha() or ch == '_':
                self.tokens.append(self._read_identifier())

            # Números (enteros, hex, float)
            elif ch.isdigit():
                self.tokens.append(self._read_number())

            # Char const
            elif ch == "'":
                self.tokens.append(self._read_char_const())

            # String
            elif ch == '"':
                self.tokens.append(self._read_string())

            # Operadores de dos caracteres y un carácter
            elif ch == '=':
                self._advance()
                if self._current() == '=':
                    self._advance()
                    self.tokens.append(Token(TokenType.EQ, '==', line, col))
                else:
                    self.tokens.append(Token(TokenType.ASSIGN, '=', line, col))

            elif ch == '!':
                self._advance()
                if self._current() == '=':
                    self._advance()
                    self.tokens.append(Token(TokenType.NEQ, '!=', line, col))
                else:
                    self.tokens.append(Token(TokenType.NOT, '!', line, col))

            elif ch == '<':
                self._advance()
                if self._current() == '=':
                    self._advance()
                    self.tokens.append(Token(TokenType.LE, '<=', line, col))
                else:
                    self.tokens.append(Token(TokenType.LT, '<', line, col))

            elif ch == '>':
                self._advance()
                if self._current() == '=':
                    self._advance()
                    self.tokens.append(Token(TokenType.GE, '>=', line, col))
                else:
                    self.tokens.append(Token(TokenType.GT, '>', line, col))

            elif ch == '|':
                self._advance()
                if self._current() == '|':
                    self._advance()
                    self.tokens.append(Token(TokenType.OR, '||', line, col))
                else:
                    raise LexerError(f"Carácter inesperado '|'", line, col)

            elif ch == '&':
                self._advance()
                if self._current() == '&':
                    self._advance()
                    self.tokens.append(Token(TokenType.AND, '&&', line, col))
                else:
                    raise LexerError(f"Carácter inesperado '&'", line, col)

            elif ch == '+':
                self._advance()
                self.tokens.append(Token(TokenType.PLUS, '+', line, col))
            elif ch == '-':
                self._advance()
                self.tokens.append(Token(TokenType.MINUS, '-', line, col))
            elif ch == '*':
                self._advance()
                self.tokens.append(Token(TokenType.TIMES, '*', line, col))
            elif ch == '/':
                self._advance()
                self.tokens.append(Token(TokenType.DIVIDE, '/', line, col))
            elif ch == '%':
                self._advance()
                self.tokens.append(Token(TokenType.MOD, '%', line, col))

            elif ch == '(':
                self._advance()
                self.tokens.append(Token(TokenType.LPAREN, '(', line, col))
            elif ch == ')':
                self._advance()
                self.tokens.append(Token(TokenType.RPAREN, ')', line, col))
            elif ch == '[':
                self._advance()
                self.tokens.append(Token(TokenType.LBRACKET, '[', line, col))
            elif ch == ']':
                self._advance()
                self.tokens.append(Token(TokenType.RBRACKET, ']', line, col))
            elif ch == '{':
                self._advance()
                self.tokens.append(Token(TokenType.LBRACE, '{', line, col))
            elif ch == '}':
                self._advance()
                self.tokens.append(Token(TokenType.RBRACE, '}', line, col))
            elif ch == ';':
                self._advance()
                self.tokens.append(Token(TokenType.SEMICOLON, ';', line, col))
            elif ch == ',':
                self._advance()
                self.tokens.append(Token(TokenType.COMMA, ',', line, col))
            elif ch == ':':
                self._advance()
                self.tokens.append(Token(TokenType.COLON, ':', line, col))

            else:
                self._advance()
                raise LexerError(f"Carácter ilegal '{ch}'", line, col)

            self._skip_ws_and_comments()

        self.tokens.append(Token(TokenType.EOF, '', self.line, self.col))
        return self.tokens
