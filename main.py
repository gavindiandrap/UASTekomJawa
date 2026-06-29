"""
=============================================================
  MAIN — Bahasa Jawa Jogja Compiler
  Tugas UAS Teknik Kompilasi
=============================================================
  Penggunaan:
    python main.py <file.jawa>           ← compile & jalankan
    python main.py <file.jawa> --debug   ← tampilkan semua fase
    python main.py <file.jawa> --output  ← simpan output .py
=============================================================
"""

import sys
import os

# ─────────────────────────────────────────
#   BANNER
# ─────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════════════════╗
║        COMPILER BAHASA JAWA JOGJA               ║
║        Tugas UAS Teknik Kompilasi               ║
╠══════════════════════════════════════════════════╣
║  Keyword:                                       ║
║   gawe      → deklarasi variabel               ║
║   critakke  → cetak ke layar (print)           ║
║   yen       → kondisi (if)                      ║
║   nek ora   → kondisi lain (else)              ║
║   selawase  → perulangan (while)               ║
║   bener     → True                              ║
║   salah     → False                             ║
║   lan       → and                               ║
║   utowo     → or                                ║
║   ora       → not                               ║
╚══════════════════════════════════════════════════╝
"""

def print_banner():
    print(BANNER)

def print_phase(name: str):
    print(f"\n{'═' * 55}")
    print(f"  FASE: {name}")
    print(f"{'═' * 55}")

def print_ok(msg: str):
    print(f"  ✓ {msg}")

def print_err(msg: str):
    print(f"  ✗ {msg}")


# ─────────────────────────────────────────
#   COMPILER PIPELINE
# ─────────────────────────────────────────
def compile_and_run(filepath: str, debug: bool = False, save_output: bool = False):
    """Pipeline kompilasi lengkap."""
    from lexer     import Lexer
    from parser    import Parser
    from ast_nodes import print_ast
    from semantic  import SemanticAnalyzer
    from optimizer import Optimizer
    from codegen   import CodeGenerator

    # Baca file
    if not os.path.exists(filepath):
        print_err(f"File tidak ditemukan: '{filepath}'")
        sys.exit(1)

    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()

    print(f"\n  File  : {filepath}")
    print(f"  Baris : {source.count(chr(10)) + 1}")

    # ────────────────────────────
    # FASE 1: LEXER
    # ────────────────────────────
    print_phase("1 — LEXER (Tokenisasi)")
    lexer  = Lexer(source)
    tokens = lexer.tokenize()

    if lexer.errors:
        print("\n[ERROR LEKSIKAL]")
        for e in lexer.errors:
            print_err(e)
        sys.exit(1)

    print_ok(f"Berhasil tokenisasi — {len(tokens)} token ditemukan")

    if debug:
        print("\n  [Token List]")
        for tok in tokens:
            print(f"    {tok}")

    # ────────────────────────────
    # FASE 2: PARSER (AST)
    # ────────────────────────────
    print_phase("2 — PARSER (Membangun AST)")
    try:
        parser = Parser(tokens)
        ast    = parser.parse()
        print_ok("AST berhasil dibangun")
    except Exception as e:
        print_err(f"Parse Error: {e}")
        sys.exit(1)

    if debug:
        print("\n  [Abstract Syntax Tree]")
        print_ast(ast, indent=1)

    # ────────────────────────────
    # FASE 3: SEMANTIC ANALYSIS
    # ────────────────────────────
    print_phase("3 — SEMANTIC ANALYSIS")
    analyzer = SemanticAnalyzer()
    ok       = analyzer.analyze(ast)
    analyzer.report()

    if not ok:
        print_err("Kompilasi dihentikan karena error semantik")
        sys.exit(1)

    print_ok("Analisis semantik selesai")

    # ────────────────────────────
    # FASE 4: OPTIMIZER
    # ────────────────────────────
    print_phase("4 — OPTIMIZER")
    opt     = Optimizer()
    opt_ast = opt.optimize(ast)
    opt.report()
    print_ok("Optimasi selesai")

    # ────────────────────────────
    # FASE 5: CODE GENERATOR
    # ────────────────────────────
    print_phase("5 — CODE GENERATOR")
    codegen = CodeGenerator()
    py_code = codegen.generate(opt_ast)
    print_ok("Kode Python berhasil di-generate")

    if debug:
        print("\n  [Kode Python yang dihasilkan]")
        print("  " + "─" * 50)
        for i, line in enumerate(py_code.splitlines(), 1):
            print(f"  {i:3d} │ {line}")
        print("  " + "─" * 50)

    # Simpan output jika diminta
    if save_output:
        out_file = filepath.replace('.jawa', '_output.py')
        with open(out_file, 'w', encoding='utf-8') as f:
            f.write(py_code)
        print_ok(f"Kode Python disimpan ke: {out_file}")

    # ────────────────────────────
    # FASE 6: EKSEKUSI
    # ────────────────────────────
    print_phase("6 — EKSEKUSI PROGRAM")
    print("  " + "─" * 50)
    try:
        exec(py_code, {})
    except Exception as e:
        print_err(f"Runtime error: {e}")
        sys.exit(1)
    print("  " + "─" * 50)
    print_ok("Program selesai dieksekusi")


# ─────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────
def main():
    print_banner()

    if len(sys.argv) < 2:
        print("  Penggunaan:")
        print("    python main.py <file.jawa>")
        print("    python main.py <file.jawa> --debug")
        print("    python main.py <file.jawa> --output")
        print("")
        print("  Contoh:")
        print("    python main.py contoh.jawa")
        print("    python main.py contoh.jawa --debug")
        sys.exit(0)

    filepath    = sys.argv[1]
    debug       = '--debug'  in sys.argv
    save_output = '--output' in sys.argv

    compile_and_run(filepath, debug=debug, save_output=save_output)


if __name__ == '__main__':
    main()
