"""
=============================================================
  AST (Abstract Syntax Tree) — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Mendefinisikan semua node pohon sintaks abstrak
=============================================================
"""


# ─────────────────────────────────────────
#   BASE NODE
# ─────────────────────────────────────────
class ASTNode:
    """Node dasar untuk semua simpul AST."""
    def __repr__(self):
        attrs = ', '.join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{self.__class__.__name__}({attrs})"


# ─────────────────────────────────────────
#   PROGRAM
# ─────────────────────────────────────────
class Program(ASTNode):
    """Root node — seluruh program."""
    def __init__(self, statements: list):
        self.statements = statements


# ─────────────────────────────────────────
#   STATEMENT NODES
# ─────────────────────────────────────────
class AssignStmt(ASTNode):
    """
    gawe <id> = <expr>
    Contoh: gawe x = 10
    """
    def __init__(self, name: str, value, line: int = 0):
        self.name  = name
        self.value = value
        self.line  = line


class PrintStmt(ASTNode):
    """
    critakke(<expr>)
    Contoh: critakke("Halo Jogja!")
    """
    def __init__(self, expr, line: int = 0):
        self.expr = expr
        self.line = line


class IfStmt(ASTNode):
    """
    yen (<condition>):
        <body>
    nek ora:
        <else_body>   ← opsional
    """
    def __init__(self, condition, body: list, else_body: list = None, line: int = 0):
        self.condition = condition
        self.body      = body
        self.else_body = else_body or []
        self.line      = line


class WhileStmt(ASTNode):
    """
    selawase (<condition>):
        <body>
    """
    def __init__(self, condition, body: list, line: int = 0):
        self.condition = condition
        self.body      = body
        self.line      = line


# ─────────────────────────────────────────
#   EXPRESSION NODES
# ─────────────────────────────────────────
class BinOp(ASTNode):
    """
    Operasi biner: expr op expr
    Contoh: x + 5, a * b, hasil >= 10
    """
    def __init__(self, left, op: str, right, line: int = 0):
        self.left  = left
        self.op    = op
        self.right = right
        self.line  = line


class UnaryOp(ASTNode):
    """
    Operasi unari: op expr
    Contoh: -x, ora bener
    """
    def __init__(self, op: str, operand, line: int = 0):
        self.op      = op
        self.operand = operand
        self.line    = line


class NumberLiteral(ASTNode):
    """Literal bilangan bulat. Contoh: 42"""
    def __init__(self, value: int, line: int = 0):
        self.value = value
        self.line  = line


class FloatLiteral(ASTNode):
    """Literal bilangan desimal. Contoh: 3.14"""
    def __init__(self, value: float, line: int = 0):
        self.value = value
        self.line  = line


class StringLiteral(ASTNode):
    """Literal string. Contoh: "Halo Jogja" """
    def __init__(self, value: str, line: int = 0):
        self.value = value   # termasuk tanda kutip
        self.line  = line


class BoolLiteral(ASTNode):
    """Literal boolean. bener = True, salah = False"""
    def __init__(self, value: bool, line: int = 0):
        self.value = value
        self.line  = line


class Identifier(ASTNode):
    """Referensi ke variabel. Contoh: x, nilai, nama_ku"""
    def __init__(self, name: str, line: int = 0):
        self.name = name
        self.line = line


# ─────────────────────────────────────────
#   PRETTY PRINTER
# ─────────────────────────────────────────
def print_ast(node, indent: int = 0):
    """Cetak AST dalam bentuk tree yang mudah dibaca."""
    prefix = "  " * indent
    branch = "  " * (indent - 1) + "└─ " if indent > 0 else ""

    if isinstance(node, Program):
        print(f"{prefix}Program")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)

    elif isinstance(node, AssignStmt):
        print(f"{branch}AssignStmt: gawe {node.name} =")
        print_ast(node.value, indent + 1)

    elif isinstance(node, PrintStmt):
        print(f"{branch}PrintStmt: critakke()")
        print_ast(node.expr, indent + 1)

    elif isinstance(node, IfStmt):
        print(f"{branch}IfStmt: yen")
        print(f"{"  " * (indent+1)}[kondisi]")
        print_ast(node.condition, indent + 2)
        print(f"{"  " * (indent+1)}[yen-body]")
        for s in node.body:
            print_ast(s, indent + 2)
        if node.else_body:
            print(f"{"  " * (indent+1)}[nek ora-body]")
            for s in node.else_body:
                print_ast(s, indent + 2)

    elif isinstance(node, WhileStmt):
        print(f"{branch}WhileStmt: selawase")
        print(f"{"  " * (indent+1)}[kondisi]")
        print_ast(node.condition, indent + 2)
        print(f"{"  " * (indent+1)}[body]")
        for s in node.body:
            print_ast(s, indent + 2)

    elif isinstance(node, BinOp):
        print(f"{branch}BinOp: '{node.op}'")
        print_ast(node.left,  indent + 1)
        print_ast(node.right, indent + 1)

    elif isinstance(node, UnaryOp):
        print(f"{branch}UnaryOp: '{node.op}'")
        print_ast(node.operand, indent + 1)

    elif isinstance(node, NumberLiteral):
        print(f"{branch}Number: {node.value}")

    elif isinstance(node, FloatLiteral):
        print(f"{branch}Float: {node.value}")

    elif isinstance(node, StringLiteral):
        print(f"{branch}String: {node.value}")

    elif isinstance(node, BoolLiteral):
        jawa = "bener" if node.value else "salah"
        print(f"{branch}Bool: {jawa} ({node.value})")

    elif isinstance(node, Identifier):
        print(f"{branch}ID: {node.name}")

    else:
        print(f"{branch}Unknown: {node}")
