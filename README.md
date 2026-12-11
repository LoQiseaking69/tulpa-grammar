# Tulpa grammar

A TextMate grammar for [Tulpa](https://github.com/LoQiseaking69/Tulpa), the language for robots and hardware. It covers `.rav` (primary) and `.tulpa` source files, plus `.tlp`, which the compiler still accepts for older files.

- Scope name: `source.tulpa`
- File: [`syntaxes/tulpa.tmLanguage.json`](syntaxes/tulpa.tmLanguage.json)
- License: MIT (this repository only. The Tulpa compiler is licensed separately under BSL 1.1.)

The grammar exists so GitHub can highlight Tulpa through [Linguist](https://github.com/github-linguist/linguist). It also works in any TextMate-compatible editor, such as VS Code, Sublime Text or TextMate.

## What it highlights

Every rule is derived from the Tulpa compiler (`src/lexer.rs`, `src/parser.rs`, `src/units.rs`, `src/builtins.rs`) and checked against all 154 `.rav` files in the Tulpa, .RAV IDE and Seph-OS repositories.

| Construct | Example | Scopes |
|---|---|---|
| Comments | `# line`, `// line`, `/* block */` | `comment.line.number-sign`, `comment.line.double-slash`, `comment.block` |
| Strings | `"text"`, `'text'`, escapes `\n \t \r \0 \\ \" \'` | `string.quoted.*`, `constant.character.escape` |
| f-strings | `f"x = {x:.2f}"`, `{{` / `}}` literals | `string.interpolated`, `meta.interpolation`, `constant.other.format-spec` |
| Numbers | `42`, `1_000`, `0xFF`, `0b1010`, `3.14`, `1e-3` | `constant.numeric.{integer,float}.{decimal,hexadecimal,binary}` |
| Quantities | `9.81[m/s^2]`, `2200[mAh]` | `meta.quantity`, `meta.unit`, `keyword.other.unit` |
| Type annotations | `v: [m/s]`, `-> [deg]?`, `name: str?` | `meta.type.unit`, `support.type.primitive`, `entity.name.type` |
| Declarations | `fn`/`def`, `let`/`const`, `struct … impl …`, `interface … : …`, `machine` | `storage.type.*`, `entity.name.*` |
| Contracts | `require`, `ensure`, `invariant`, `assert`, `result'`, `x'` | `keyword.other.contract`, `variable.language.result`, `variable.other.primed` |
| State machines | `state Idle { enter { … } on part(m) if m < 2[kg] => Picking }` | `meta.machine`, `meta.state`, `meta.transition`, `entity.name.type.state` |
| Timing and safety rules | `when … for 25[ms]`, `after … within 300[ms] ensure …`, `always … else` | `keyword.control.temporal` |
| Modules | `import "lib" as m`, `from "x" import a`, `use a::b::*`, `Mod::fn` | `keyword.control.import`, `entity.name.namespace` |
| Macros | `every!(…)`, `define_test!(…)`, `define_macro!(name, …)` | `support.function.macro`, `entity.name.function.macro` |
| Lambdas and pipes | `xs \|> map(\|v\| v * 2)`, `fn(x) => x + 1` | `keyword.operator.pipe`, `variable.parameter` |

Context-sensitive words (`state`, `on`, `enter`, `exit`, `after`, `within`, `from`, `as`) are highlighted only where the parser treats them as keywords. Everywhere else they are ordinary identifiers.

## Building

The JSON is generated. Edit [`tools/build_grammar.py`](tools/build_grammar.py), then run:

```sh
python3 tools/build_grammar.py syntaxes/tulpa.tmLanguage.json
```

The script needs only the Python standard library.

## Validation

- Every regex compiles with PCRE using the flags Linguist's `grammar-compiler` uses (`PCRE_DUPNAMES | PCRE_UTF8 | PCRE_NEWLINE_ANYCRLF`). All 145 compile with no structural errors.
- Tokenizing all 154 real Tulpa files with `vscode-textmate` leaves every begin/end region closed at end of file, and no line takes more than 50 ms.

## Known limits

- `|` in a `match` arm (`0 | 1 => …`) is scoped as an operator, the same as bitwise or. Only the parser can tell them apart.
- A `{ … }` block and a dict literal share `meta.block`. Inside it, `name:` at the start of an entry is scoped as a dict key.
- Names starting with a capital letter followed by `(` are scoped as function calls. Struct constructors look exactly like calls.
