"""
=============================================================
  OPTIMIZER — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Optimasi AST sebelum code generation
  Teknik:
    v Constant Folding  - hitung ekspresi konstan saat kompilasi
    v Dead Code Elim.   - hapus branch yen yang kondisinya selalu False
    v Constant Prop.    - ganti ID dengan nilainya jika konstan
=============================================================
"""

from ast_nodes import (
    Program, AssignStmt, PrintStmt, IfStmt, WhileStmt,
    BinOp, UnaryOp,
    NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral, Identifier
)


class Optimizer:
    def __init__(self):
        self._const_env = {}
        self.optimizations = []

    # ── ENTRY POINT ──────────────────────
    def optimize(self, program: Program) -> Program:
        new_stmts = []
        for stmt in program.statements:
            result = self.opt_stmt(stmt)
            if result is not None:
                new_stmts.append(result)
        return Program(new_stmts)

    # ── STATEMENTS ───────────────────────
    def opt_stmt(self, node):
        if isinstance(node, AssignStmt):
            return self._opt_assign(node)
        if isinstance(node, PrintStmt):
            return PrintStmt(self.opt_expr(node.expr), node.line)
        if isinstance(node, IfStmt):
            return self._opt_if(node)
        if isinstance(node, WhileStmt):
            return self._opt_while(node)
        return node

    def _opt_assign(self, node):
        new_val = self.opt_expr(node.value)
        if isinstance(new_val, (NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral)):
            self._const_env[node.name] = new_val
        else:
            self._const_env.pop(node.name, None)
        return AssignStmt(node.name, new_val, node.line)

    def _opt_if(self, node):
        new_cond = self.opt_expr(node.condition)
        if isinstance(new_cond, BoolLiteral):
            if new_cond.value:
                self.optimizations.append(
                    f"Baris {node.line}: Dead code eliminated - yen selalu bener, cabang nek ora dihapus")
                new_body = [s for s in [self.opt_stmt(s) for s in node.body] if s]
                return IfStmt(new_cond, new_body, [], node.line)
            else:
                self.optimizations.append(
                    f"Baris {node.line}: Dead code eliminated - yen selalu salah, body utama dihapus")
                if node.else_body:
                    new_else = [s for s in [self.opt_stmt(s) for s in node.else_body] if s]
                    return IfStmt(new_cond, [], new_else, node.line)
                return None
        new_body = [s for s in [self.opt_stmt(s) for s in node.body] if s]
        new_else = [s for s in [self.opt_stmt(s) for s in node.else_body] if s]
        return IfStmt(new_cond, new_body, new_else, node.line)

    def _opt_while(self, node):
        # Invalidate variables mutated inside loop body
        mutated = self._collect_assigned(node.body)
        for name in mutated:
            self._const_env.pop(name, None)

        new_cond = self.opt_expr(node.condition)
        if isinstance(new_cond, BoolLiteral) and not new_cond.value:
            self.optimizations.append(
                f"Baris {node.line}: Dead code eliminated - selawase(salah) tidak pernah dieksekusi, dihapus")
            return None
        new_body = [s for s in [self.opt_stmt(s) for s in node.body] if s]
        return WhileStmt(new_cond, new_body, node.line)

    def _collect_assigned(self, stmts):
        names = set()
        for stmt in stmts:
            if isinstance(stmt, AssignStmt):
                names.add(stmt.name)
            elif isinstance(stmt, IfStmt):
                names |= self._collect_assigned(stmt.body)
                names |= self._collect_assigned(stmt.else_body)
            elif isinstance(stmt, WhileStmt):
                names |= self._collect_assigned(stmt.body)
        return names

    # ── EXPRESSIONS ──────────────────────
    def opt_expr(self, node):
        if isinstance(node, Identifier):
            if node.name in self._const_env:
                const_node = self._const_env[node.name]
                self.optimizations.append(
                    f"Baris {node.line}: Constant propagation - '{node.name}' -> {self._lit_str(const_node)}")
                return const_node
            return node

        if isinstance(node, (NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral)):
            return node

        if isinstance(node, UnaryOp):
            return self._opt_unary(node)

        if isinstance(node, BinOp):
            return self._opt_binop(node)

        return node

    def _opt_unary(self, node):
        operand = self.opt_expr(node.operand)
        if node.op == '-':
            if isinstance(operand, NumberLiteral):
                self.optimizations.append(f"Baris {node.line}: Constant folding - -{operand.value} = {-operand.value}")
                return NumberLiteral(-operand.value, node.line)
            if isinstance(operand, FloatLiteral):
                self.optimizations.append(f"Baris {node.line}: Constant folding - -{operand.value} = {-operand.value}")
                return FloatLiteral(-operand.value, node.line)
        if node.op == 'ora' and isinstance(operand, BoolLiteral):
            result = not operand.value
            self.optimizations.append(
                f"Baris {node.line}: Constant folding - ora {'bener' if operand.value else 'salah'} = {'bener' if result else 'salah'}")
            return BoolLiteral(result, node.line)
        return UnaryOp(node.op, operand, node.line)

    def _opt_binop(self, node):
        left  = self.opt_expr(node.left)
        right = self.opt_expr(node.right)
        op    = node.op
        lv    = self._get_val(left)
        rv    = self._get_val(right)
        if lv is not None and rv is not None:
            try:
                result = self._compute(lv, op, rv)
                self.optimizations.append(
                    f"Baris {node.line}: Constant folding - {lv} {op} {rv} = {result}")
                return self._make_literal(result, node.line)
            except Exception:
                pass
        return BinOp(left, op, right, node.line)

    # ── HELPERS ──────────────────────────
    def _get_val(self, node):
        if isinstance(node, (NumberLiteral, FloatLiteral, BoolLiteral)):
            return node.value
        if isinstance(node, StringLiteral):
            return node.value.strip('"\'')
        return None

    def _make_literal(self, value, line):
        if isinstance(value, bool):   return BoolLiteral(value, line)
        if isinstance(value, int):    return NumberLiteral(value, line)
        if isinstance(value, float):  return FloatLiteral(value, line)
        if isinstance(value, str):    return StringLiteral(f'"{value}"', line)
        return NumberLiteral(value, line)

    def _compute(self, left, op, right):
        ops = {
            '+': lambda a,b: a+b, '-': lambda a,b: a-b,
            '*': lambda a,b: a*b, '/': lambda a,b: a/b,
            '==': lambda a,b: a==b, '!=': lambda a,b: a!=b,
            '<': lambda a,b: a<b,  '>': lambda a,b: a>b,
            '<=': lambda a,b: a<=b, '>=': lambda a,b: a>=b,
            'lan': lambda a,b: a and b, 'utowo': lambda a,b: a or b,
        }
        if op not in ops: raise ValueError(f"Unknown op: {op}")
        return ops[op](left, right)

    def _lit_str(self, node):
        if isinstance(node, BoolLiteral): return 'bener' if node.value else 'salah'
        return str(node.value)

    def report(self):
        if self.optimizations:
            print("\n[OPTIMASI YANG DILAKUKAN]")
            for o in self.optimizations:
                print(f"  v {o}")
        else:
            print("  (Tidak ada optimasi tambahan)")
