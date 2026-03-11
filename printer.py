# printer.py - Impresión del AST en forma de árbol

from ast_nodes import *


class ASTPrinter:
    """Recorre el AST e imprime el árbol con sangría."""

    def __init__(self, indent_char='│   ', branch='├── ', last_branch='└── '):
        self._indent_char  = indent_char
        self._branch       = branch
        self._last_branch  = last_branch

    def print(self, node: ASTNode):
        lines = self._build(node, '', True)
        print('\n'.join(lines))

    def _build(self, node, prefix, is_last):
        if node is None:
            return [prefix + ('└── ' if is_last else '├── ') + '<None>']

        connector = self._last_branch if is_last else self._branch
        lines     = [prefix + connector + self._label(node)]
        child_prefix = prefix + ('    ' if is_last else self._indent_char)
        children  = self._children(node)

        for i, (child_label, child_node) in enumerate(children):
            child_is_last = (i == len(children) - 1)
            if isinstance(child_node, list):
                lines.append(child_prefix + (self._last_branch if child_is_last else self._branch) + child_label)
                list_prefix = child_prefix + ('    ' if child_is_last else self._indent_char)
                for j, item in enumerate(child_node):
                    lines += self._build(item, list_prefix, j == len(child_node) - 1)
            elif isinstance(child_node, ASTNode):
                lines += self._build(child_node, child_prefix, child_is_last)
            else:
                # Valor escalar
                lines.append(child_prefix + (self._last_branch if child_is_last else self._branch)
                             + f'{child_label}: {child_node}')
        return lines

    # ---etiqueta del nodo
    def _label(self, node):
        if isinstance(node, ProgramNode):
            return f'PROGRAM  name={node.name}'
        if isinstance(node, BlockNode):
            return f'BLOCK  ({len(node.statements)} sentencias)'
        if isinstance(node, VarDeclNode):
            decls = ', '.join(
                f'{n}[{s.value}]' if s else n
                for n, s in node.declarators
            )
            return f'DEC_VAR  {node.var_type}  {decls}'
        if isinstance(node, AssignNode):
            return 'ASSIGN'
        if isinstance(node, ReturnNode):
            return 'RETURN'
        if isinstance(node, IfNode):
            return 'IF'
        if isinstance(node, WhileNode):
            return 'WHILE'
        if isinstance(node, DoWhileNode):
            return 'DO_WHILE'
        if isinstance(node, ForNode):
            return (f'FOR  init={node.init_var}  '
                    f'update={node.update_var}')
        if isinstance(node, SwitchNode):
            return f'SWITCH  ({len(node.cases)} casos)'
        if isinstance(node, PrintNode):
            return f'PRINT  ({len(node.args)} args)'
        if isinstance(node, InputNode):
            return f'INPUT  ({len(node.variables)} vars)'
        if isinstance(node, BinaryOpNode):
            return f'BINARY_OP  {node.op!r}'
        if isinstance(node, UnaryOpNode):
            return f'UNARY_OP  {node.op!r}'
        if isinstance(node, VarNode):
            return f'VAR  {node.name}'
        if isinstance(node, IndexNode):
            return f'INDEX  {node.name}'
        if isinstance(node, IntConstNode):
            return f'INT_CONST  {node.value}'
        if isinstance(node, HexConstNode):
            return f'HEX_CONST  {node.value}'
        if isinstance(node, FloatConstNode):
            return f'FLOAT_CONST  {node.value}'
        if isinstance(node, CharConstNode):
            return f'CHAR_CONST  {node.value!r}'
        if isinstance(node, StringConstNode):
            return f'STRING_CONST  "{node.value}"'
        return type(node).__name__

    # ----hijos del nodo
    def _children(self, node):
        children = []
        if isinstance(node, ProgramNode):
            children.append(('block', node.block))

        elif isinstance(node, BlockNode):
            for i, s in enumerate(node.statements):
                children.append((f'stmt[{i}]', s))

        elif isinstance(node, AssignNode):
            children.append(('variable', node.variable))
            children.append(('expr',     node.expr))

        elif isinstance(node, ReturnNode):
            if node.expr:
                children.append(('expr', node.expr))

        elif isinstance(node, IfNode):
            children.append(('condition',   node.condition))
            children.append(('then',        node.then_branch))
            if node.else_branch:
                children.append(('else', node.else_branch))

        elif isinstance(node, WhileNode):
            children.append(('condition', node.condition))
            children.append(('body',      node.body))

        elif isinstance(node, DoWhileNode):
            children.append(('body',      node.body))
            children.append(('condition', node.condition))

        elif isinstance(node, ForNode):
            if node.init_expr:
                children.append(('init_expr', node.init_expr))
            if node.condition:
                children.append(('condition', node.condition))
            if node.update_expr:
                children.append(('update_expr', node.update_expr))
            children.append(('body', node.body))

        elif isinstance(node, SwitchNode):
            children.append(('expr', node.expr))
            for i, (case_expr, stmts) in enumerate(node.cases):
                children.append((f'case[{i}].expr',  case_expr))
                children.append((f'case[{i}].stmts', stmts))
            if node.default_stmts is not None:
                children.append(('default', node.default_stmts))

        elif isinstance(node, PrintNode):
            for i, arg in enumerate(node.args):
                children.append((f'arg[{i}]', arg))

        elif isinstance(node, InputNode):
            for i, var in enumerate(node.variables):
                children.append((f'var[{i}]', var))

        elif isinstance(node, BinaryOpNode):
            children.append(('left',  node.left))
            children.append(('right', node.right))

        elif isinstance(node, UnaryOpNode):
            children.append(('operand', node.operand))

        elif isinstance(node, IndexNode):
            children.append(('index', node.index))

        return children
