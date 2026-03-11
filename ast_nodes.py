# ast_nodes.py - Nodos del Árbol de Sintaxis Abstracta para Pseudo-C

class ASTNode:
    """Clase base para todos los nodos del AST."""
    def accept(self, visitor):
        method = 'visit_' + type(self).__name__
        return getattr(visitor, method, visitor.generic_visit)(self)


# Programa
class ProgramNode(ASTNode):
    """Nodo raíz: program id BLOQUE"""
    def __init__(self, name, block):
        self.name  = name   
        self.block = block  


# Bloque y sentencias
class BlockNode(ASTNode):
    """{ ORDEN* } — lista de sentencias/declaraciones"""
    def __init__(self, statements):
        self.statements = statements   # list[ASTNode]


class VarDeclNode(ASTNode):
    """DEC_VAR: TIPO id [, id]* ;  con soporte de arreglos: id[CONS]"""
    def __init__(self, var_type, declarators):
        self.var_type    = var_type      # str: 'int' | 'char' | 'float'
        self.declarators = declarators   # list[(name:str, size:ASTNode|None)]


class AssignNode(ASTNode):
    """variable = E ;"""
    def __init__(self, variable, expr):
        self.variable = variable   
        self.expr     = expr       


class ReturnNode(ASTNode):
    """return [E] ;"""
    def __init__(self, expr=None):
        self.expr = expr   

# Control de flujo
class IfNode(ASTNode):
    """if ( E ) ORDEN [else ORDEN]"""
    def __init__(self, condition, then_branch, else_branch=None):
        self.condition   = condition    
        self.then_branch = then_branch 
        self.else_branch = else_branch  


class WhileNode(ASTNode):
    """while ( E ) ORDEN"""
    def __init__(self, condition, body):
        self.condition = condition  
        self.body      = body        


class DoWhileNode(ASTNode):
    """do ORDEN while ( E ) ;"""
    def __init__(self, body, condition):
        self.body      = body       
        self.condition = condition   


class ForNode(ASTNode):
    """for ( id = E ; E ; id = E ) ORDEN"""
    def __init__(self, init_var, init_expr, condition, update_var, update_expr, body):
        self.init_var    = init_var     
        self.init_expr   = init_expr    
        self.condition   = condition    
        self.update_var  = update_var   
        self.update_expr = update_expr  
        self.body        = body         


class SwitchNode(ASTNode):
    """switch ( E ) { case E : ORDEN* ... [default: ORDEN*] }"""
    def __init__(self, expr, cases, default_stmts):
        self.expr          = expr           
        self.cases         = cases          
        self.default_stmts = default_stmts  


# E/S

class PrintNode(ASTNode):
    """print ( E [, E]* ) ;"""
    def __init__(self, args):
        self.args = args   


class InputNode(ASTNode):
    """input ( variable [, variable]* ) ;"""
    def __init__(self, variables):
        self.variables = variables   


# Expresiones
class BinaryOpNode(ASTNode):
    """E op E"""
    def __init__(self, op, left, right):
        self.op    = op     # str: '+', '-', '*', '/', '%', '==', '!=', etc.
        self.left  = left   
        self.right = right  #


class UnaryOpNode(ASTNode):
    """op E  (solo '!' por ahora)"""
    def __init__(self, op, operand):
        self.op      = op      
        self.operand = operand  


class VarNode(ASTNode):
    """Referencia a variable simple: id"""
    def __init__(self, name):
        self.name = name   


class IndexNode(ASTNode):
    """Acceso a arreglo: id [ E ]"""
    def __init__(self, name, index):
        self.name  = name    
        self.index = index  


class IntConstNode(ASTNode):
    def __init__(self, value):
        self.value = value   


class HexConstNode(ASTNode):
    def __init__(self, value):
        self.value = value   


class FloatConstNode(ASTNode):
    def __init__(self, value):
        self.value = value   


class CharConstNode(ASTNode):
    def __init__(self, value):
        self.value = value  


class StringConstNode(ASTNode):
    def __init__(self, value):
        self.value = value  
