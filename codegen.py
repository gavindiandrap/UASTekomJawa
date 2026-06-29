"""
=============================================================
  CODE GENERATOR — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Generate kode Python dari AST yang sudah dioptimasi
=============================================================
"""

from ast_nodes import (
    Program, AssignStmt, PrintStmt, IfStmt, WhileStmt,
    BinOp, UnaryOp,
    NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral, Identifier
)


class CodeGenerator:
    """
    Mengubah AST → kode Python yang valid dan bisa langsung dijalankan.
    Menggunakan pendekatan string generation dengan indentasi manual.
    """

    def __init__(self, indent_size: int = 4):
        self._indent      = 0
        self._indent_size = indent_size
        self._lines       : list[str] = []

    # ─────────────────────────────────────
    #   ENTRY POINT
    # ─────────────────────────────────────
    def generate(self, program: Program) -> str:
        """Hasilkan kode Python sebagai string."""
        self._lines = []
        self._emit_header()

        for stmt in program.statements:
            self._gen_stmt(stmt)

        return '\n'.join(self._lines) + '\n'

    # ─────────────────────────────────────
    #   EMIT UTILITIES
    # ─────────────────────────────────────
    def _emit(self, line: str = ''):
        """Tambahkan satu baris dengan indentasi saat ini."""
        prefix = ' ' * (self._indent * self._indent_size)
        self._lines.append(prefix + line)

    def _emit_header(self):
        self._lines += [
            "# ─────────────────────────────────────────────",
            "# Kode ini di-generate otomatis oleh",
            "# Compiler Bahasa Jawa Jogja",
            "# Tugas UAS Teknik Kompilasi",
            "# ─────────────────────────────────────────────",
            "",
        ]

    # ─────────────────────────────────────
    #   STATEMENT GENERATOR
    # ─────────────────────────────────────
    def _gen_stmt(self, node):
        if isinstance(node, AssignStmt):
            self._gen_assign(node)
        elif isinstance(node, PrintStmt):
            self._gen_print(node)
        elif isinstance(node, IfStmt):
            self._gen_if(node)
        elif isinstance(node, WhileStmt):
            self._gen_while(node)

    def _gen_assign(self, node: AssignStmt):
        expr = self._gen_expr(node.value)
        self._emit(f"{node.name} = {expr}")

    def _gen_print(self, node: PrintStmt):
        expr = self._gen_expr(node.expr)
        self._emit(f"print({expr})")

    def _gen_if(self, node: IfStmt):
        cond = self._gen_expr(node.condition)
        self._emit(f"if {cond}:")
        self._indent += 1
        if node.body:
            for stmt in node.body:
                self._gen_stmt(stmt)
        else:
            self._emit("pass")
        self._indent -= 1

        if node.else_body:
            self._emit("else:")
            self._indent += 1
            for stmt in node.else_body:
                self._gen_stmt(stmt)
            self._indent -= 1

    def _gen_while(self, node: WhileStmt):
        cond = self._gen_expr(node.condition)
        self._emit(f"while {cond}:")
        self._indent += 1
        if node.body:
            for stmt in node.body:
                self._gen_stmt(stmt)
        else:
            self._emit("pass")
        self._indent -= 1

    # ─────────────────────────────────────
    #   EXPRESSION GENERATOR
    # ─────────────────────────────────────
    def _gen_expr(self, node) -> str:
        """Kembalikan representasi Python dari ekspresi sebagai string."""

        if isinstance(node, NumberLiteral):
            return str(node.value)

        if isinstance(node, FloatLiteral):
            return str(node.value)

        if isinstance(node, StringLiteral):
            # nilai sudah ada tanda kutip dari lexer
            return node.value

        if isinstance(node, BoolLiteral):
            return 'True' if node.value else 'False'

        if isinstance(node, Identifier):
            return node.name

        if isinstance(node, UnaryOp):
            return self._gen_unary(node)

        if isinstance(node, BinOp):
            return self._gen_binop(node)

        return 'None'

    def _gen_unary(self, node: UnaryOp) -> str:
        operand = self._gen_expr(node.operand)
        if node.op == '-':
            return f"(-{operand})"
        if node.op == 'ora':
            return f"(not {operand})"
        return operand

    def _gen_binop(self, node: BinOp) -> str:
        left  = self._gen_expr(node.left)
        right = self._gen_expr(node.right)
        op    = node.op

        # Map operator Jawa → Python
        op_map = {
            '+'    : '+',
            '-'    : '-',
            '*'    : '*',
            '/'    : '/',
            '=='   : '==',
            '!='   : '!=',
            '<'    : '<',
            '>'    : '>',
            '<='   : '<=',
            '>='   : '>=',
            'lan'  : 'and',
            'utowo': 'or',
        }
        py_op = op_map.get(op, op)
        return f"({left} {py_op} {right})"


# ─────────────────────────────────────────
#   RUN STANDALONE
# ─────────────────────────────────────────
if __name__ == '__main__':
    import sys
    from lexer      import Lexer
    from parser     import Parser
    from semantic   import SemanticAnalyzer
    from optimizer  import Optimizer

    if len(sys.argv) < 2:
        print("Penggunaan: python codegen.py <file.jawa>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        source = f.read()

    print("=" * 55)
    print("  CODE GENERATOR — Bahasa Jawa Jogja")
    print("=" * 55)

    tokens  = Lexer(source).tokenize()
    ast     = Parser(tokens).parse()
    opt_ast = Optimizer().optimize(ast)

    codegen = CodeGenerator()
    py_code = codegen.generate(opt_ast)

    print("\n[KODE PYTHON YANG DIHASILKAN]")
    print("─" * 55)
    print(py_code)
