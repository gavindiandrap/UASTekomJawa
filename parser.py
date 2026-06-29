"""
=============================================================
  PARSER — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Mengubah list token menjadi AST berdasarkan grammar
=============================================================

  Grammar (ringkas):
    program     → statement* EOF
    statement   → assign_stmt | print_stmt | if_stmt | while_stmt
    assign_stmt → GAWE ID ASSIGN expr NEWLINE
    print_stmt  → CRITAKKE LPAREN expr RPAREN NEWLINE
    if_stmt     → YEN LPAREN condition RPAREN COLON NEWLINE
                      INDENT statement+ DEDENT
                  (NEK_ORA COLON NEWLINE INDENT statement+ DEDENT)?
    while_stmt  → SELAWASE LPAREN condition RPAREN COLON NEWLINE
                      INDENT statement+ DEDENT
    condition   → expr (compop expr)? | ORA expr | expr LAN/UTOWO expr
    expr        → term ((PLUS|MINUS) term)*
    term        → factor ((MULT|DIV) factor)*
    factor      → NUMBER | FLOAT | STRING | BOOL | ID | LPAREN expr RPAREN
                | MINUS factor | ORA factor
=============================================================
"""

from lexer    import TokenType, Token
from ast_nodes import (
    Program, AssignStmt, PrintStmt, IfStmt, WhileStmt,
    BinOp, UnaryOp,
    NumberLiteral, FloatLiteral, StringLiteral, BoolLiteral, Identifier
)

COMP_OPS = {
    TokenType.EQ, TokenType.NEQ,
    TokenType.LT, TokenType.GT,
    TokenType.LTE, TokenType.GTE,
}


class ParseError(Exception):
    """Error saat parsing."""
    pass


class Parser:
    """
    Recursive-descent parser untuk Bahasa Jawa Jogja.
    Setiap metode mewakili satu aturan grammar.
    """

    def __init__(self, tokens: list[Token]):
        # Hapus NEWLINE ganda dan awal agar lebih mudah diproses
        self.tokens = [t for t in tokens if t.type != TokenType.NEWLINE or self._keep_newline(tokens, t)]
        self.tokens = tokens   # simpan semua; newline penting untuk statement boundary
        self.pos    = 0

    # ─────────────────────────────────────────
    #   UTILITY
    # ─────────────────────────────────────────
    def _keep_newline(self, tokens, t):
        return True  # difilter manual di parse_statement

    def current(self) -> Token:
        """Token saat ini."""
        while self.pos < len(self.tokens) and self.tokens[self.pos].type == TokenType.NEWLINE:
            # NEWLINE penting sebagai pemisah statement — jangan skip di sini
            break
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, None)

    def peek_type(self) -> str:
        return self.current().type

    def eat(self, expected_type: str) -> Token:
        """
        Konsumsi token bertipe expected_type.
        Raise ParseError jika tidak cocok.
        """
        tok = self.current()
        if tok.type == expected_type:
            self.pos += 1
            return tok
        raise ParseError(
            f"Baris {tok.line}: Diharapkan '{expected_type}', "
            f"tapi mendapat '{tok.type}' (nilai: {tok.value!r})"
        )

    def skip_newlines(self):
        """Lewati semua NEWLINE."""
        while self.peek_type() == TokenType.NEWLINE:
            self.pos += 1

    # ─────────────────────────────────────────
    #   PARSE ENTRY
    # ─────────────────────────────────────────
    def parse(self) -> Program:
        """program → statement* EOF"""
        self.skip_newlines()
        stmts = []
        while self.peek_type() != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt is not None:
                stmts.append(stmt)
            self.skip_newlines()
        return Program(stmts)

    # ─────────────────────────────────────────
    #   STATEMENT
    # ─────────────────────────────────────────
    def parse_statement(self):
        """Arahkan ke parse_* yang sesuai berdasarkan token saat ini."""
        tok = self.current()

        if tok.type == TokenType.GAWE:
            return self.parse_assign()

        elif tok.type == TokenType.CRITAKKE:
            return self.parse_print()

        elif tok.type == TokenType.YEN:
            return self.parse_if()

        elif tok.type == TokenType.SELAWASE:
            return self.parse_while()

        elif tok.type in (TokenType.NEWLINE, TokenType.DEDENT, TokenType.INDENT):
            self.pos += 1
            return None

        else:
            raise ParseError(
                f"Baris {tok.line}: Statement tidak dikenal dimulai dengan "
                f"'{tok.value}' (tipe: {tok.type})"
            )

    # ─────────────────────────────────────────
    #   ASSIGN: gawe ID = expr
    # ─────────────────────────────────────────
    def parse_assign(self) -> AssignStmt:
        tok  = self.eat(TokenType.GAWE)
        line = tok.line
        name = self.eat(TokenType.ID).value
        self.eat(TokenType.ASSIGN)
        value = self.parse_expr()
        self.skip_newlines()
        return AssignStmt(name, value, line)

    # ─────────────────────────────────────────
    #   PRINT: critakke(expr)
    # ─────────────────────────────────────────
    def parse_print(self) -> PrintStmt:
        tok  = self.eat(TokenType.CRITAKKE)
        line = tok.line
        self.eat(TokenType.LPAREN)
        expr = self.parse_expr()
        self.eat(TokenType.RPAREN)
        self.skip_newlines()
        return PrintStmt(expr, line)

    # ─────────────────────────────────────────
    #   IF: yen (cond): NEWLINE INDENT body DEDENT [nek ora: ...]
    # ─────────────────────────────────────────
    def parse_if(self) -> IfStmt:
        tok  = self.eat(TokenType.YEN)
        line = tok.line
        self.eat(TokenType.LPAREN)
        cond = self.parse_condition()
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        self.skip_newlines()
        self.eat(TokenType.INDENT)

        body = []
        while self.peek_type() not in (TokenType.DEDENT, TokenType.EOF):
            stmt = self.parse_statement()
            if stmt: body.append(stmt)

        self.eat(TokenType.DEDENT)
        self.skip_newlines()

        else_body = []
        if self.peek_type() == TokenType.NEK_ORA:
            self.eat(TokenType.NEK_ORA)
            self.eat(TokenType.COLON)
            self.skip_newlines()
            self.eat(TokenType.INDENT)
            while self.peek_type() not in (TokenType.DEDENT, TokenType.EOF):
                stmt = self.parse_statement()
                if stmt: else_body.append(stmt)
            self.eat(TokenType.DEDENT)
            self.skip_newlines()

        return IfStmt(cond, body, else_body, line)

    # ─────────────────────────────────────────
    #   WHILE: selawase (cond): NEWLINE INDENT body DEDENT
    # ─────────────────────────────────────────
    def parse_while(self) -> WhileStmt:
        tok  = self.eat(TokenType.SELAWASE)
        line = tok.line
        self.eat(TokenType.LPAREN)
        cond = self.parse_condition()
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        self.skip_newlines()
        self.eat(TokenType.INDENT)

        body = []
        while self.peek_type() not in (TokenType.DEDENT, TokenType.EOF):
            stmt = self.parse_statement()
            if stmt: body.append(stmt)

        self.eat(TokenType.DEDENT)
        self.skip_newlines()
        return WhileStmt(cond, body, line)

    # ─────────────────────────────────────────
    #   CONDITION
    # ─────────────────────────────────────────
    def parse_condition(self):
        """
        condition → ORA expr
                  | expr (compop expr)?
                  | expr LAN expr
                  | expr UTOWO expr
        """
        # negasi: ora <expr>
        if self.peek_type() == TokenType.ORA:
            tok = self.eat(TokenType.ORA)
            operand = self.parse_expr()
            return UnaryOp('ora', operand, tok.line)

        left = self.parse_expr()

        # logika ganda
        if self.peek_type() == TokenType.LAN:
            tok = self.eat(TokenType.LAN)
            right = self.parse_expr()
            return BinOp(left, 'lan', right, tok.line)

        if self.peek_type() == TokenType.UTOWO:
            tok = self.eat(TokenType.UTOWO)
            right = self.parse_expr()
            return BinOp(left, 'utowo', right, tok.line)

        # operator perbandingan
        if self.peek_type() in COMP_OPS:
            op_tok = self.current()
            self.pos += 1
            right = self.parse_expr()
            return BinOp(left, op_tok.value, right, op_tok.line)

        return left

    # ─────────────────────────────────────────
    #   EXPR: term ((+|-) term)*
    # ─────────────────────────────────────────
    def parse_expr(self):
        node = self.parse_term()
        while self.peek_type() in (TokenType.PLUS, TokenType.MINUS):
            op_tok = self.current()
            self.pos += 1
            right  = self.parse_term()
            node   = BinOp(node, op_tok.value, right, op_tok.line)
        return node

    # ─────────────────────────────────────────
    #   TERM: factor ((*|/) factor)*
    # ─────────────────────────────────────────
    def parse_term(self):
        node = self.parse_factor()
        while self.peek_type() in (TokenType.MULT, TokenType.DIV):
            op_tok = self.current()
            self.pos += 1
            right  = self.parse_factor()
            node   = BinOp(node, op_tok.value, right, op_tok.line)
        return node

    # ─────────────────────────────────────────
    #   FACTOR (unit terkecil)
    # ─────────────────────────────────────────
    def parse_factor(self):
        tok = self.current()

        if tok.type == TokenType.NUMBER:
            self.pos += 1
            return NumberLiteral(tok.value, tok.line)

        if tok.type == TokenType.FLOAT:
            self.pos += 1
            return FloatLiteral(tok.value, tok.line)

        if tok.type == TokenType.STRING:
            self.pos += 1
            return StringLiteral(tok.value, tok.line)

        if tok.type == TokenType.BOOL:
            self.pos += 1
            return BoolLiteral(tok.value, tok.line)

        if tok.type == TokenType.ID:
            self.pos += 1
            return Identifier(tok.value, tok.line)

        # Ekspresi dalam kurung
        if tok.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.parse_expr()
            self.eat(TokenType.RPAREN)
            return node

        # Minus unary: -x, -5
        if tok.type == TokenType.MINUS:
            self.pos += 1
            operand = self.parse_factor()
            return UnaryOp('-', operand, tok.line)

        # ORA di dalam ekspresi (not)
        if tok.type == TokenType.ORA:
            self.pos += 1
            operand = self.parse_factor()
            return UnaryOp('ora', operand, tok.line)

        raise ParseError(
            f"Baris {tok.line}: Token tidak terduga '{tok.value}' (tipe: {tok.type})"
        )


# ─────────────────────────────────────────
#   RUN STANDALONE
# ─────────────────────────────────────────
if __name__ == '__main__':
    import sys
    from lexer     import Lexer
    from ast_nodes import print_ast

    if len(sys.argv) < 2:
        print("Penggunaan: python parser.py <file.jawa>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        source = f.read()

    print("=" * 55)
    print("  PARSER OUTPUT — Bahasa Jawa Jogja")
    print("=" * 55)

    lexer  = Lexer(source)
    tokens = lexer.tokenize()

    if lexer.errors:
        for e in lexer.errors: print(f"  Lexer Error: {e}")
        sys.exit(1)

    try:
        parser = Parser(tokens)
        ast    = parser.parse()
        print_ast(ast)
    except ParseError as e:
        print(f"\n  ✗ Parse Error: {e}")
