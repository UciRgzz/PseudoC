# main.py - Punto de entrada del Analizador Sintáctico Pseudo-C

import sys
import io

# Forzar UTF-8 en la salida estándar (necesario en Windows)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from lexer   import Lexer, LexerError
from parser  import Parser, ParseError
from printer import ASTPrinter


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <archivo_fuente>")
        sys.exit(1)

    filepath = sys.argv[1]

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{filepath}'")
        sys.exit(1)

    # ── Análisis léxico
    try:
        lexer  = Lexer(source)
        tokens = lexer.tokenize()
    except LexerError as e:
        print(f"Error léxico  [línea {e.line}, col {e.col}]: {e}")
        sys.exit(1)

    # (opcional) mostrar tokens
    if '--tokens' in sys.argv:
        print("=== TOKENS ===")
        for tok in tokens:
            print(f"  {tok}")
        print()

    # ── Análisis sintáctico
    try:
        parser = Parser(tokens)
        ast    = parser.parse()
    except ParseError as e:
        tok = e.token
        print(f"Error sintáctico  [línea {tok.line}, col {tok.col}]: {e}")
        sys.exit(1)

    # ── Imprimir árbol de sintaxis
    print("=== ÁRBOL DE SINTAXIS ===")
    printer = ASTPrinter()
    printer.print(ast)


if __name__ == '__main__':
    main()
