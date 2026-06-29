# Grammar Bahasa Jawa Jogja (Javanese Compiler)

## 1. KEYWORD MAPPING

| Bahasa Inggris | Bahasa Jawa Jogja | Keterangan         |
|----------------|-------------------|--------------------|
| if             | yen               | kondisi jika       |
| else           | nek ora           | kondisi jika tidak |
| while          | selawase          | perulangan         |
| print          | critakke          | cetak ke layar     |
| var/assign     | gawe              | deklarasi variabel |
| true           | bener             | nilai benar        |
| false          | salah             | nilai salah        |
| and            | lan               | logika dan         |
| or             | utowo             | logika atau        |
| not            | ora               | logika negasi      |

## 2. GRAMMAR (BNF / Context-Free Grammar)

```
program         → statement* EOF

statement       → assign_stmt
                | print_stmt
                | if_stmt
                | while_stmt

assign_stmt     → 'gawe' ID '=' expr NEWLINE

print_stmt      → 'critakke' '(' expr ')' NEWLINE

if_stmt         → 'yen' '(' condition ')' ':' NEWLINE
                      INDENT statement+ DEDENT
                  ( 'nek ora' ':' NEWLINE
                      INDENT statement+ DEDENT )?

while_stmt      → 'selawase' '(' condition ')' ':' NEWLINE
                      INDENT statement+ DEDENT

condition       → expr ( ('==' | '!=' | '<' | '>' | '<=' | '>=') expr )?
                | expr 'lan' expr
                | expr 'utowo' expr
                | 'ora' expr

expr            → term ( ('+' | '-') term )*

term            → factor ( ('*' | '/') factor )*

factor          → NUMBER
                | FLOAT
                | STRING
                | 'bener'
                | 'salah'
                | ID
                | '(' expr ')'
                | '-' factor

```

## 3. TOKEN TYPES

- `NUMBER`    : bilangan bulat, contoh: `42`, `100`
- `FLOAT`     : bilangan desimal, contoh: `3.14`, `2.5`
- `STRING`    : teks dalam kutip, contoh: `"halo"`, `'jawa'`
- `ID`        : nama variabel, contoh: `x`, `nilai`, `nama_ku`
- `ASSIGN`    : operator `=`
- `PLUS`      : operator `+`
- `MINUS`     : operator `-`
- `MULT`      : operator `*`
- `DIV`       : operator `/`
- `EQ`        : operator `==`
- `NEQ`       : operator `!=`
- `LT`        : operator `<`
- `GT`        : operator `>`
- `LTE`       : operator `<=`
- `GTE`       : operator `>=`
- `LPAREN`    : `(`
- `RPAREN`    : `)`
- `COLON`     : `:`
- `NEWLINE`   : baris baru
- `INDENT`    : indentasi masuk (seperti Python)
- `DEDENT`    : indentasi keluar

## 4. CONTOH PROGRAM BAHASA JAWA

```
gawe x = 10
gawe y = 20
gawe hasil = x + y

critakke("Hasil penjumlahan:")
critakke(hasil)

yen (hasil > 25):
    critakke("Akeh tenan!")
nek ora:
    critakke("Cilik ae")

gawe i = 0
selawase (i < 3):
    critakke(i)
    gawe i = i + 1
```

## 5. FASE KOMPILASI

1. **Lexer**        → tokenisasi kode sumber Jawa
2. **Parser**       → membangun AST (Abstract Syntax Tree)
3. **AST**          → representasi pohon sintaks
4. **Semantic**     → cek tipe, cek variabel belum terdefinisi
5. **Optimizer**    → constant folding, dead code elimination
6. **Code Gen**     → hasilkan kode Python yang bisa dijalankan
