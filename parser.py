# parser.py - Analizador Sintáctico (Descendente Recursivo) para Pseudo-C

from tokens import Token, TokenType
from ast_nodes import *


class ParseError(Exception):
    def __init__(self, message, token):
        super().__init__(message)
        self.token = token
        self.line  = token.line
        self.col   = token.col


class Parser:
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos    = 0

    # --utilidades
    def _current(self) -> Token:
        return self.tokens[self.pos]

    def _peek(self, offset=1) -> Token:
        p = self.pos + offset
        if p < len(self.tokens):
            return self.tokens[p]
        return self.tokens[-1]   

    def _advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.type != TokenType.EOF:
            self.pos += 1
        return tok

    def _check(self, *types) -> bool:
        return self._current().type in types

    def _match(self, *types) -> bool:
        if self._check(*types):
            self._advance()
            return True
        return False

    def _expect(self, ttype: TokenType, msg: str = None) -> Token:
        if self._current().type == ttype:
            return self._advance()
        tok = self._current()
        err = msg or f"Se esperaba '{ttype.name}' pero se encontró '{tok.lexeme}'"
        raise ParseError(err, tok)

    # --tipos / constantes
    def _is_type(self):
        return self._check(TokenType.INT, TokenType.CHAR, TokenType.FLOAT)

    def _is_const(self):
        return self._check(
            TokenType.INT_CONST, TokenType.HEX_CONST,
            TokenType.FLOAT_CONST, TokenType.CHAR_CONST
        )

    # --INICIO
    def parse(self) -> ProgramNode:
        node = self._parse_inicio()
        self._expect(TokenType.EOF, "Se esperaba fin de archivo")
        return node

    def _parse_inicio(self) -> ProgramNode:
        """INICIO → program id BLOQUE"""
        self._expect(TokenType.PROGRAM, "Se esperaba 'program'")
        name_tok = self._expect(TokenType.ID, "Se esperaba identificador de programa")
        block    = self._parse_bloque()
        return ProgramNode(name_tok.lexeme, block)

    # --BLOQUE
    def _parse_bloque(self) -> BlockNode:
        """BLOQUE → { ORDEN* }"""
        self._expect(TokenType.LBRACE, "Se esperaba '{'")
        stmts = []
        while not self._check(TokenType.RBRACE, TokenType.EOF):
            stmts.append(self._parse_orden())
        self._expect(TokenType.RBRACE, "Se esperaba '}'")
        return BlockNode(stmts)

    # --ORDEN
    def _parse_orden(self) -> ASTNode:
        """
        ORDEN → DEC_VAR | IN | OUT | BLOQUE | BLOQUE_IF | BLOQUE_DO
              | BLOQUE_WHILE | BLOQUE_FOR | BLOQUE_SWITCH
              | return [E] ;
              | variable = E ;
        """
        tok = self._current()

        # Declaración de variable
        if self._is_type():
            return self._parse_dec_var()

        # Bloque anidado
        if tok.type == TokenType.LBRACE:
            return self._parse_bloque()

        # Estructuras de control
        if tok.type == TokenType.IF:
            return self._parse_bloque_if()
        if tok.type == TokenType.DO:
            return self._parse_bloque_do()
        if tok.type == TokenType.WHILE:
            return self._parse_bloque_while()
        if tok.type == TokenType.FOR:
            return self._parse_bloque_for()
        if tok.type == TokenType.SWITCH:
            return self._parse_bloque_switch()

        # return
        if tok.type == TokenType.RETURN:
            return self._parse_return()

       
        if tok.type == TokenType.PRINT:
            return self._parse_out()
        if tok.type == TokenType.INPUT:
            return self._parse_in()

        if tok.type == TokenType.ID:
            return self._parse_assign_or_expr()

        raise ParseError(f"Sentencia inesperada '{tok.lexeme}'", tok)

    # ---DEC_VAR
    def _parse_dec_var(self) -> VarDeclNode:
        """DEC_VAR → TIPO id [[ CONS ]] { , id [[ CONS ]] } ;"""
        type_tok = self._advance()   # int | char | float
        var_type = type_tok.lexeme

        declarators = []
        while True:
            id_tok = self._expect(TokenType.ID, f"Se esperaba identificador en declaración de '{var_type}'")
            size = None
            if self._check(TokenType.LBRACKET):
                self._advance()   # [
                size = self._parse_cons()
                self._expect(TokenType.RBRACKET, "Se esperaba ']'")
            declarators.append((id_tok.lexeme, size))
            if not self._match(TokenType.COMMA):
                break

        self._expect(TokenType.SEMICOLON, "Se esperaba ';' al final de declaración")
        return VarDeclNode(var_type, declarators)

    # --CONS
    def _parse_cons(self) -> ASTNode:
        """CONS → int_const | hex_const | float_const | char_const"""
        tok = self._current()
        if tok.type == TokenType.INT_CONST:
            self._advance()
            return IntConstNode(tok.lexeme)
        if tok.type == TokenType.HEX_CONST:
            self._advance()
            return HexConstNode(tok.lexeme)
        if tok.type == TokenType.FLOAT_CONST:
            self._advance()
            return FloatConstNode(tok.lexeme)
        if tok.type == TokenType.CHAR_CONST:
            self._advance()
            return CharConstNode(tok.lexeme)
        raise ParseError("Se esperaba una constante", tok)

    # --variable
    def _parse_variable(self) -> ASTNode:
        """variable → id [ [ CONS ] ]"""
        id_tok = self._expect(TokenType.ID, "Se esperaba identificador")
        if self._check(TokenType.LBRACKET):
            self._advance()   # [
            idx = self._parse_cons()
            self._expect(TokenType.RBRACKET, "Se esperaba ']'")
            return IndexNode(id_tok.lexeme, idx)
        return VarNode(id_tok.lexeme)

    # --asignación o expr sola
    def _parse_assign_or_expr(self) -> ASTNode:
        """
        Distingue:
          - variable = E ;   → AssignNode
          - E ;              → expresión sola (llamada a función, etc.)
        """
        # Guarda posición para backtrack manual
        saved_pos = self.pos

        # Intenta parsear variable seguida de '='
        try:
            var = self._parse_variable()
            if self._check(TokenType.ASSIGN):
                self._advance()   # =
                expr = self._parse_expr()
                self._expect(TokenType.SEMICOLON, "Se esperaba ';'")
                return AssignNode(var, expr)
            else:
                
                self.pos = saved_pos
        except ParseError:
            self.pos = saved_pos

        expr = self._parse_expr()
        self._expect(TokenType.SEMICOLON, "Se esperaba ';'")
        return expr

    # --return
    def _parse_return(self) -> ReturnNode:
        self._advance()   # return
        if self._check(TokenType.SEMICOLON):
            self._advance()
            return ReturnNode()
        expr = self._parse_expr()
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' después de return")
        return ReturnNode(expr)

    # -- OUT / IN
    def _parse_out(self) -> PrintNode:
        """OUT → print ( E {, E} ) ;"""
        self._advance()   # print
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de print")
        args = [self._parse_expr()]
        while self._match(TokenType.COMMA):
            args.append(self._parse_expr())
        self._expect(TokenType.RPAREN, "Se esperaba ')' en print")
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' después de print")
        return PrintNode(args)

    def _parse_in(self) -> InputNode:
        """IN → input ( variable {, variable} ) ;"""
        self._advance()   # input
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de input")
        variables = [self._parse_variable()]
        while self._match(TokenType.COMMA):
            variables.append(self._parse_variable())
        self._expect(TokenType.RPAREN, "Se esperaba ')' en input")
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' después de input")
        return InputNode(variables)

    # --BLOQUE_IF
    def _parse_bloque_if(self) -> IfNode:
        """BLOQUE_IF → if ( E ) ORDEN [else ORDEN]"""
        self._advance()   # if
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de if")
        cond = self._parse_expr()
        self._expect(TokenType.RPAREN, "Se esperaba ')' en if")
        then_br = self._parse_orden()
        else_br = None
        if self._match(TokenType.ELSE):
            else_br = self._parse_orden()
        return IfNode(cond, then_br, else_br)

    #--BLOQUE_WHILE
    def _parse_bloque_while(self) -> WhileNode:
        """BLOQUE_WHILE → while ( E ) ORDEN"""
        self._advance()   # while
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de while")
        cond = self._parse_expr()
        self._expect(TokenType.RPAREN, "Se esperaba ')' en while")
        body = self._parse_orden()
        return WhileNode(cond, body)

    # ---BLOQUE_DO
    def _parse_bloque_do(self) -> DoWhileNode:
        """BLOQUE_DO → do ORDEN while ( E ) ;"""
        self._advance()   # do
        body = self._parse_orden()
        self._expect(TokenType.WHILE, "Se esperaba 'while' después de cuerpo do")
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de while en do-while")
        cond = self._parse_expr()
        self._expect(TokenType.RPAREN, "Se esperaba ')' en do-while")
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' al final de do-while")
        return DoWhileNode(body, cond)

    # --BLOQUE_FOR
    def _parse_bloque_for(self) -> ForNode:
        """BLOQUE_FOR → for ( id = E ; E ; id = E ) ORDEN"""
        self._advance()   # for
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de for")

        # Inicialización (puede estar vacía)
        init_var  = None
        init_expr = None
        if not self._check(TokenType.SEMICOLON):
            init_id  = self._expect(TokenType.ID, "Se esperaba identificador en init de for")
            self._expect(TokenType.ASSIGN, "Se esperaba '=' en init de for")
            init_var  = init_id.lexeme
            init_expr = self._parse_expr()
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' en for")

        # Condición (puede estar vacía)
        cond = None
        if not self._check(TokenType.SEMICOLON):
            cond = self._parse_expr()
        self._expect(TokenType.SEMICOLON, "Se esperaba ';' en for")

        # Actualización (puede estar vacía)
        update_var  = None
        update_expr = None
        if not self._check(TokenType.RPAREN):
            upd_id = self._expect(TokenType.ID, "Se esperaba identificador en actualización de for")
            self._expect(TokenType.ASSIGN, "Se esperaba '=' en actualización de for")
            update_var  = upd_id.lexeme
            update_expr = self._parse_expr()

        self._expect(TokenType.RPAREN, "Se esperaba ')' en for")
        body = self._parse_orden()
        return ForNode(init_var, init_expr, cond, update_var, update_expr, body)

    # ----BLOQUE_SWITCH
    def _parse_bloque_switch(self) -> SwitchNode:
        """BLOQUE_SWITCH → switch ( E ) { (case E : ORDEN* | default : ORDEN*)* }"""
        self._advance()   # switch
        self._expect(TokenType.LPAREN, "Se esperaba '(' después de switch")
        expr = self._parse_expr()
        self._expect(TokenType.RPAREN, "Se esperaba ')' en switch")
        self._expect(TokenType.LBRACE, "Se esperaba '{' en switch")

        cases         = []
        default_stmts = None

        while not self._check(TokenType.RBRACE, TokenType.EOF):
            if self._check(TokenType.CASE):
                self._advance()   # case
                case_expr = self._parse_expr()
                self._expect(TokenType.COLON, "Se esperaba ':' después de case")
                stmts = []
                while not self._check(TokenType.CASE, TokenType.DEFAULT,
                                      TokenType.RBRACE, TokenType.EOF):
                    stmts.append(self._parse_orden())
                cases.append((case_expr, stmts))

            elif self._check(TokenType.DEFAULT):
                self._advance()   # default
                self._expect(TokenType.COLON, "Se esperaba ':' después de default")
                stmts = []
                while not self._check(TokenType.CASE, TokenType.DEFAULT,
                                      TokenType.RBRACE, TokenType.EOF):
                    stmts.append(self._parse_orden())
                default_stmts = stmts

            else:
                # ORDEN dentro de switch (sin case/default)
                cases_stmts = cases[-1][1] if cases else []
                cases_stmts.append(self._parse_orden())

        self._expect(TokenType.RBRACE, "Se esperaba '}' al final de switch")
        return SwitchNode(expr, cases, default_stmts)

    #--EXPRESIONES (precedencia)
    # E  → e1 { || e1 }
    # e1 → e2 { && e2 }
    # e2 → [!] e3
    # e3 → e4 { (== | != | < | <= | > | >=) e4 }
    # e4 → e5 { (+ | -) e5 }
    # e5 → e6 { (* | / | %) e6 }
    # e6 → OP  |  CONS  |  ( E )  |  id [[ E ]]

    def _parse_expr(self) -> ASTNode:
        """E → e1 { || e1 }"""
        node = self._parse_e1()
        while self._check(TokenType.OR):
            op = self._advance().lexeme
            right = self._parse_e1()
            node = BinaryOpNode(op, node, right)
        return node

    def _parse_e1(self) -> ASTNode:
        """e1 → e2 { && e2 }"""
        node = self._parse_e2()
        while self._check(TokenType.AND):
            op = self._advance().lexeme
            right = self._parse_e2()
            node = BinaryOpNode(op, node, right)
        return node

    def _parse_e2(self) -> ASTNode:
        """e2 → [!] e3"""
        if self._check(TokenType.NOT):
            op = self._advance().lexeme
            operand = self._parse_e3()
            return UnaryOpNode(op, operand)
        return self._parse_e3()

    def _parse_e3(self) -> ASTNode:
        """e3 → e4 { relop e4 }"""
        node = self._parse_e4()
        while self._check(TokenType.EQ, TokenType.NEQ, TokenType.LT,
                           TokenType.LE, TokenType.GT, TokenType.GE):
            op = self._advance().lexeme
            right = self._parse_e4()
            node = BinaryOpNode(op, node, right)
        return node

    def _parse_e4(self) -> ASTNode:
        """e4 → e5 { (+|-) e5 }"""
        node = self._parse_e5()
        while self._check(TokenType.PLUS, TokenType.MINUS):
            op = self._advance().lexeme
            right = self._parse_e5()
            node = BinaryOpNode(op, node, right)
        return node

    def _parse_e5(self) -> ASTNode:
        """e5 → e6 { (*|/|%) e6 }"""
        node = self._parse_e6()
        while self._check(TokenType.TIMES, TokenType.DIVIDE, TokenType.MOD):
            op = self._advance().lexeme
            right = self._parse_e6()
            node = BinaryOpNode(op, node, right)
        return node

    def _parse_e6(self) -> ASTNode:
        """e6 → id [[ E ]] | CONS | ( E ) | OP (unario - o +)"""
        tok = self._current()

        # Unario + o -
        if tok.type in (TokenType.PLUS, TokenType.MINUS):
            op = self._advance().lexeme
            operand = self._parse_e6()
            return UnaryOpNode(op, operand)

        # Constantes
        if tok.type == TokenType.INT_CONST:
            self._advance()
            return IntConstNode(tok.lexeme)
        if tok.type == TokenType.HEX_CONST:
            self._advance()
            return HexConstNode(tok.lexeme)
        if tok.type == TokenType.FLOAT_CONST:
            self._advance()
            return FloatConstNode(tok.lexeme)
        if tok.type == TokenType.CHAR_CONST:
            self._advance()
            return CharConstNode(tok.lexeme)
        if tok.type == TokenType.STRING_CONST:
            self._advance()
            return StringConstNode(tok.lexeme)

        # Expresión parentizada
        if tok.type == TokenType.LPAREN:
            self._advance()   # (
            node = self._parse_expr()
            self._expect(TokenType.RPAREN, "Se esperaba ')' en expresión")
            return node

        # Identificador o acceso a arreglo
        if tok.type == TokenType.ID:
            self._advance()
            if self._check(TokenType.LBRACKET):
                self._advance()   # [
                idx = self._parse_expr()
                self._expect(TokenType.RBRACKET, "Se esperaba ']' en acceso a arreglo")
                return IndexNode(tok.lexeme, idx)
            return VarNode(tok.lexeme)

        raise ParseError(f"Expresión inesperada: '{tok.lexeme}'", tok)
