"""
=============================================================
  LEXER — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Fungsi: Memecah kode sumber menjadi daftar token
=============================================================
"""

import re

# ─────────────────────────────────────────
#   TOKEN TYPES
# ─────────────────────────────────────────
class TokenType:
    # Literal
    NUMBER   = 'NUMBER'
    FLOAT    = 'FLOAT'
    STRING   = 'STRING'
    BOOL     = 'BOOL'

    # Keyword Bahasa Jawa
    GAWE     = 'GAWE'       # var / assign
    CRITAKKE = 'CRITAKKE'   # print
    YEN      = 'YEN'        # if
    NEK_ORA  = 'NEK_ORA'    # else
    SELAWASE = 'SELAWASE'   # while
    BENER    = 'BENER'      # true
    SALAH    = 'SALAH'      # false
    LAN      = 'LAN'        # and
    UTOWO    = 'UTOWO'      # or
    ORA      = 'ORA'        # not

    # Identifier
    ID       = 'ID'

    # Operator aritmatika
    PLUS     = 'PLUS'
    MINUS    = 'MINUS'
    MULT     = 'MULT'
    DIV      = 'DIV'

    # Operator perbandingan
    EQ       = 'EQ'         # ==
    NEQ      = 'NEQ'        # !=
    LTE      = 'LTE'        # <=
    GTE      = 'GTE'        # >=
    LT       = 'LT'         # <
    GT       = 'GT'         # >

    # Operator assignment
    ASSIGN   = 'ASSIGN'     # =

    # Delimiter
    LPAREN   = 'LPAREN'     # (
    RPAREN   = 'RPAREN'     # )
    COLON    = 'COLON'      # :
    NEWLINE  = 'NEWLINE'
    INDENT   = 'INDENT'
    DEDENT   = 'DEDENT'
    EOF      = 'EOF'


# ─────────────────────────────────────────
#   TOKEN CLASS
# ─────────────────────────────────────────
class Token:
    def __init__(self, type_, value, line=0, col=0):
        self.type  = type_
        self.value = value
        self.line  = line
        self.col   = col

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, baris={self.line}, kolom={self.col})"


# ─────────────────────────────────────────
#   KEYWORD TABLE
# ─────────────────────────────────────────
KEYWORDS = {
    'gawe'    : TokenType.GAWE,
    'critakke': TokenType.CRITAKKE,
    'yen'     : TokenType.YEN,
    'selawase': TokenType.SELAWASE,
    'bener'   : TokenType.BENER,
    'salah'   : TokenType.SALAH,
    'lan'     : TokenType.LAN,
    'utowo'   : TokenType.UTOWO,
    'ora'     : TokenType.ORA,
}

# "nek ora" adalah dua kata → ditangani khusus di lexer
NEK_ORA_PATTERN = re.compile(r'nek\s+ora\b')


# ─────────────────────────────────────────
#   LEXER CLASS
# ─────────────────────────────────────────
class Lexer:
    """
    Tokenizer untuk Bahasa Jawa Jogja.
    Menggunakan pendekatan line-by-line untuk mendeteksi INDENT/DEDENT
    seperti cara kerja Python's tokenizer.
    """

    def __init__(self, source_code: str):
        self.source = source_code
        self.lines  = source_code.splitlines()
        self.tokens : list[Token] = []
        self.errors : list[str]   = []

    # ── PUBLIC ────────────────────────────
    def tokenize(self) -> list[Token]:
        """Jalankan tokenisasi dan kembalikan list token."""
        indent_stack = [0]   # stack level indentasi

        for line_no, raw_line in enumerate(self.lines, start=1):
            # Lewati baris kosong & komentar (#)
            stripped = raw_line.lstrip()
            if not stripped or stripped.startswith('#'):
                continue

            # Hitung level indentasi
            indent_level = len(raw_line) - len(raw_line.lstrip())

            # Deteksi INDENT
            if indent_level > indent_stack[-1]:
                indent_stack.append(indent_level)
                self.tokens.append(Token(TokenType.INDENT, indent_level, line_no, 0))

            # Deteksi DEDENT (bisa lebih dari satu level)
            while indent_level < indent_stack[-1]:
                indent_stack.pop()
                self.tokens.append(Token(TokenType.DEDENT, indent_stack[-1], line_no, 0))

            # Tokenisasi isi baris
            self._tokenize_line(stripped, line_no)

            # Tambahkan NEWLINE di akhir setiap baris bermakna
            self.tokens.append(Token(TokenType.NEWLINE, '\n', line_no, len(stripped)))

        # Tutup semua indentasi yang tersisa
        while len(indent_stack) > 1:
            indent_stack.pop()
            self.tokens.append(Token(TokenType.DEDENT, 0, len(self.lines), 0))

        self.tokens.append(Token(TokenType.EOF, None))
        return self.tokens

    # ── PRIVATE ───────────────────────────
    def _tokenize_line(self, line: str, line_no: int):
        """Tokenisasi satu baris kode."""
        pos = 0
        length = len(line)

        while pos < length:
            # Skip whitespace
            if line[pos].isspace():
                pos += 1
                continue

            # Cek komentar inline
            if line[pos] == '#':
                break

            # ── "nek ora" (dua kata, cek duluan) ──
            m = NEK_ORA_PATTERN.match(line[pos:])
            if m:
                self.tokens.append(Token(TokenType.NEK_ORA, 'nek ora', line_no, pos))
                pos += m.end()
                continue

            # ── STRING ──
            if line[pos] in ('"', "'"):
                quote = line[pos]
                end   = line.find(quote, pos + 1)
                if end == -1:
                    self.errors.append(f"Baris {line_no}: String tidak ditutup dengan '{quote}'")
                    break
                value = line[pos:end+1]
                self.tokens.append(Token(TokenType.STRING, value, line_no, pos))
                pos = end + 1
                continue

            # ── FLOAT ──
            m = re.match(r'\d+\.\d+', line[pos:])
            if m:
                self.tokens.append(Token(TokenType.FLOAT, float(m.group()), line_no, pos))
                pos += m.end()
                continue

            # ── NUMBER ──
            m = re.match(r'\d+', line[pos:])
            if m:
                self.tokens.append(Token(TokenType.NUMBER, int(m.group()), line_no, pos))
                pos += m.end()
                continue

            # ── IDENTIFIER / KEYWORD ──
            m = re.match(r'[a-zA-Z_]\w*', line[pos:])
            if m:
                word = m.group()
                ttype = KEYWORDS.get(word, TokenType.ID)
                # bener / salah diperlakukan sebagai BOOL juga
                if ttype in (TokenType.BENER, TokenType.SALAH):
                    val = True if ttype == TokenType.BENER else False
                    self.tokens.append(Token(TokenType.BOOL, val, line_no, pos))
                else:
                    self.tokens.append(Token(ttype, word, line_no, pos))
                pos += m.end()
                continue

            # ── OPERATOR 2 KARAKTER ──
            two = line[pos:pos+2]
            if two == '==':
                self.tokens.append(Token(TokenType.EQ,  '==', line_no, pos)); pos += 2; continue
            if two == '!=':
                self.tokens.append(Token(TokenType.NEQ, '!=', line_no, pos)); pos += 2; continue
            if two == '<=':
                self.tokens.append(Token(TokenType.LTE, '<=', line_no, pos)); pos += 2; continue
            if two == '>=':
                self.tokens.append(Token(TokenType.GTE, '>=', line_no, pos)); pos += 2; continue

            # ── OPERATOR 1 KARAKTER ──
            ch = line[pos]
            single_map = {
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.MULT,
                '/': TokenType.DIV,
                '=': TokenType.ASSIGN,
                '<': TokenType.LT,
                '>': TokenType.GT,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                ':': TokenType.COLON,
            }
            if ch in single_map:
                self.tokens.append(Token(single_map[ch], ch, line_no, pos))
                pos += 1
                continue

            # ── KARAKTER TIDAK DIKENAL ──
            self.errors.append(f"Baris {line_no}, kolom {pos}: Karakter ilegal '{ch}'")
            pos += 1


# ─────────────────────────────────────────
#   RUN STANDALONE
# ─────────────────────────────────────────
if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Penggunaan: python lexer.py <file.jawa>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        source = f.read()

    lexer = Lexer(source)
    tokens = lexer.tokenize()

    print("=" * 55)
    print("  LEXER OUTPUT — Bahasa Jawa Jogja")
    print("=" * 55)
    for tok in tokens:
        print(f"  {tok}")

    if lexer.errors:
        print("\n[KESALAHAN LEKSIKAL]")
        for err in lexer.errors:
            print(f"  ✗ {err}")
    else:
        print("\n✓ Tokenisasi berhasil tanpa error")
