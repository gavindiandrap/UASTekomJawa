"""
=============================================================
  SEMANTIC ANALYZER — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Analisis semantik — cek variabel, tipe, dan logika
  Tugas:
    ✓ Cek variabel belum dideklarasikan sebelum dipakai
    ✓ Inferensi tipe sederhana (number, float, string, bool)
    ✓ Cek operasi antara tipe yang tidak kompatibel
    ✓ Peringatan variabel didefinisikan tapi tidak pernah dipakai
=============================================================
"""

from ast_nodes import (
    Program, AssignStmt, PrintStmt, IfStmt, WhileStmt,
    BinOp, UnaryOp,
    NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral, Identifier
)


class SemanticError(Exception):
    pass


# ─────────────────────────────────────────
#   SYMBOL TABLE
# ─────────────────────────────────────────
class SymbolTable:
    """Tabel simbol sederhana (satu scope / flat)."""

    def __init__(self):
        self._vars  : dict[str, dict] = {}   # nama → {type, defined_line, used}
        self.errors : list[str]       = []
        self.warnings: list[str]      = []

    def define(self, name: str, inferred_type: str, line: int):
        self._vars[name] = {'type': inferred_type, 'line': line, 'used': False}

    def lookup(self, name: str, use_line: int) -> str | None:
        if name not in self._vars:
            self.errors.append(
                f"Baris {use_line}: Variabel '{name}' digunakan sebelum dideklarasikan "
                f"(gunakan 'gawe {name} = ...' terlebih dahulu)"
            )
            return None
        self._vars[name]['used'] = True
        return self._vars[name]['type']

    def check_unused(self):
        for name, info in self._vars.items():
            if not info['used']:
                self.warnings.append(
                    f"Baris {info['line']}: Variabel '{name}' dideklarasikan tapi tidak pernah dipakai"
                )


# ─────────────────────────────────────────
#   SEMANTIC ANALYZER
# ─────────────────────────────────────────
class SemanticAnalyzer:
    """
    Visitor-style semantic analyzer.
    Jalan melewati setiap node AST dan lakukan pengecekan.
    """

    def __init__(self):
        self.symbols  = SymbolTable()
        self.errors   = self.symbols.errors
        self.warnings = self.symbols.warnings

    # ── ENTRY POINT ──────────────────────
    def analyze(self, node: Program) -> bool:
        """Analisis seluruh program. Kembalikan True jika tidak ada error."""
        for stmt in node.statements:
            self.visit_stmt(stmt)

        self.symbols.check_unused()

        return len(self.errors) == 0

    # ── STATEMENT VISITOR ────────────────
    def visit_stmt(self, node):
        if isinstance(node, AssignStmt):
            self._assign(node)
        elif isinstance(node, PrintStmt):
            self._print(node)
        elif isinstance(node, IfStmt):
            self._if(node)
        elif isinstance(node, WhileStmt):
            self._while(node)

    def _assign(self, node: AssignStmt):
        val_type = self.visit_expr(node.value)
        self.symbols.define(node.name, val_type, node.line)

    def _print(self, node: PrintStmt):
        self.visit_expr(node.expr)   # pastikan ekspresi valid

    def _if(self, node: IfStmt):
        self.visit_expr(node.condition)
        for stmt in node.body:
            self.visit_stmt(stmt)
        for stmt in node.else_body:
            self.visit_stmt(stmt)

    def _while(self, node: WhileStmt):
        self.visit_expr(node.condition)
        for stmt in node.body:
            self.visit_stmt(stmt)

    # ── EXPRESSION VISITOR ───────────────
    def visit_expr(self, node) -> str:
        """
        Kunjungi ekspresi dan kembalikan inferensi tipe:
        'number', 'float', 'string', 'bool', 'unknown'
        """
        if isinstance(node, NumberLiteral):
            return 'number'

        if isinstance(node, FloatLiteral):
            return 'float'

        if isinstance(node, StringLiteral):
            return 'string'

        if isinstance(node, BoolLiteral):
            return 'bool'

        if isinstance(node, Identifier):
            t = self.symbols.lookup(node.name, node.line)
            return t or 'unknown'

        if isinstance(node, UnaryOp):
            return self._unary(node)

        if isinstance(node, BinOp):
            return self._binop(node)

        return 'unknown'

    def _unary(self, node: UnaryOp) -> str:
        operand_type = self.visit_expr(node.operand)

        if node.op == '-':
            if operand_type == 'string':
                self.errors.append(
                    f"Baris {node.line}: Operator '-' tidak bisa dipakai pada string"
                )
            return operand_type

        if node.op == 'ora':
            # 'ora' (not) lazimnya untuk boolean, tapi izinkan dengan peringatan
            if operand_type not in ('bool', 'unknown'):
                self.warnings.append(
                    f"Baris {node.line}: Operator 'ora' dipakai pada tipe '{operand_type}' "
                    f"(biasanya untuk bool)"
                )
            return 'bool'

        return 'unknown'

    def _binop(self, node: BinOp) -> str:
        left_type  = self.visit_expr(node.left)
        right_type = self.visit_expr(node.right)
        op         = node.op

        # Operator logika → return bool
        if op in ('lan', 'utowo'):
            return 'bool'

        # Operator perbandingan → return bool
        if op in ('==', '!=', '<', '>', '<=', '>='):
            # String hanya bisa dibandingkan sama/tidak sama
            if left_type == 'string' and op not in ('==', '!='):
                self.errors.append(
                    f"Baris {node.line}: String hanya bisa dibandingkan dengan '==' atau '!='"
                )
            # Cek campuran tipe yang tidak masuk akal
            if left_type != right_type and 'unknown' not in (left_type, right_type):
                if not (left_type in ('number','float') and right_type in ('number','float')):
                    self.warnings.append(
                        f"Baris {node.line}: Membandingkan tipe berbeda: "
                        f"'{left_type}' {op} '{right_type}'"
                    )
            return 'bool'

        # Operator aritmatika
        if op in ('+', '-', '*', '/'):
            # String + string boleh (konkatenasi)
            if op == '+' and left_type == 'string' and right_type == 'string':
                return 'string'
            # String dengan operasi aritmatika lain → error
            if left_type == 'string' or right_type == 'string':
                self.errors.append(
                    f"Baris {node.line}: Operasi '{op}' tidak bisa dipakai pada string"
                )
                return 'unknown'
            # Number + float → float
            if 'float' in (left_type, right_type):
                return 'float'
            return 'number'

        return 'unknown'

    # ── REPORT ───────────────────────────
    def report(self):
        """Cetak semua error dan warning."""
        if self.errors:
            print("\n[KESALAHAN SEMANTIK]")
            for e in self.errors:
                print(f"  ✗ {e}")
        if self.warnings:
            print("\n[PERINGATAN SEMANTIK]")
            for w in self.warnings:
                print(f"  ⚠ {w}")
        if not self.errors and not self.warnings:
            print("  ✓ Tidak ada error atau peringatan semantik")


# ─────────────────────────────────────────
#   RUN STANDALONE
# ─────────────────────────────────────────
if __name__ == '__main__':
    import sys
    from lexer   import Lexer
    from parser  import Parser

    if len(sys.argv) < 2:
        print("Penggunaan: python semantic.py <file.jawa>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        source = f.read()

    print("=" * 55)
    print("  SEMANTIC ANALYZER — Bahasa Jawa Jogja")
    print("=" * 55)

    tokens = Lexer(source).tokenize()
    ast    = Parser(tokens).parse()

    analyzer = SemanticAnalyzer()
    ok       = analyzer.analyze(ast)
    analyzer.report()

    if ok:
        print("\n✓ Analisis semantik selesai tanpa error")
    else:
        print("\n✗ Ditemukan error semantik")
        sys.exit(1)
