#!/usr/bin/env python3
"""Builds syntaxes/tulpa.tmLanguage.json: python3 tools/build_grammar.py syntaxes/tulpa.tmLanguage.json

Every rule cites the Tulpa compiler code it mirrors (LoQiseaking69/Tulpa src/lexer.rs, src/parser.rs,
src/units.rs, src/builtins.rs, src/ext.rs, src/interp.rs). Edit this file, not the JSON."""
import json, sys

ID = r"[\p{L}_][\p{L}\p{M}\p{N}_]*"            # lexer.rs: is_alphabetic|_ then is_alphanumeric|_
NB = r"(?<![\p{L}\p{M}\p{N}_])"                   # not glued to a preceding identifier char
NE = r"(?![\p{L}\p{M}\p{N}_'])"                   # word end (a trailing ' would make it a primed ident)
NODOT = r"(?:(?<=\.\.)|(?<!\.))"                  # not a field name after '.', but allow after '..'
DEC = r"\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d[\d_]*)?"   # lexer.rs read_number
HEX = r"0[xX][0-9a-fA-F_]+"
BIN = r"0[bB][01_]+"
NUM_ANY = f"(?:{HEX}|{BIN}|{DEC})"

BUILTIN_TYPES = "any int float num number str bool list dict fn nil task range quantity signal".split()  # ext.rs type_matches
BUILTIN_FNS = ("abs acos all any append_file asin atan atan2 await_all bin bool bytes ceil check choice chr clamp cos "
               "decode degrees derive dict enumerate eprint error exit exp filter float floor format hex hypot implements "
               "input int int_from_bytes int_to_bytes items join_all keys len lerp list log log10 map max micros millis min "
               "now ord pow print println quantity radians randint random range read_bytes read_file reduce repr reversed "
               "round signal sin sleep sleep_ms sorted sqrt str sum tan type values write_bytes write_file write_out zip").split()  # builtins.rs GLOBALS
BUILTIN_MACROS = ("simple_loop repeat every time_execution log_message println print format vec assert_eq dbg "
                  "unwrap_or_default define_test define_macro").split()  # interp.rs macro_call + parser.rs define_macro!
BUILTIN_CONSTS = "PI TAU E HIGH LOW ARGS SCRIPT".split()  # builtins.rs install + main.rs ARGS + SCRIPT

def alt(words):
    return "(?:" + "|".join(sorted(set(words), key=lambda w: (-len(w), w))) + ")"

def kw(words):
    return f"{NODOT}{NB}{alt(words)}{NE}"

S = ".tulpa"

g = {
    "$schema": "https://raw.githubusercontent.com/martinring/tmlanguage/master/tmlanguage.json",
    "name": "Tulpa",
    "scopeName": "source.tulpa",
    "fileTypes": ["rav", "tulpa", "tlp"],
    "patterns": [{"include": "#statements"}],
    "repository": {}
}
R = g["repository"]

R["statements"] = {"patterns": [
    {"include": "#comments"},
    {"include": "#struct"},
    {"include": "#machine"},
    {"include": "#interface"},
    {"include": "#function"},
    {"include": "#deadline"},
    {"include": "#import"},
    {"include": "#use"},
    {"include": "#declaration"},
    {"include": "#define-macro"},
    {"include": "#catch"},
    {"include": "#expression"},
]}

R["expression"] = {"patterns": [
    {"include": "#comments"},
    {"include": "#strings"},
    {"include": "#quantity"},
    {"include": "#numbers"},
    {"include": "#lambda"},
    {"include": "#function"},
    {"include": "#primed"},
    {"include": "#keywords"},
    {"include": "#macro-call"},
    {"include": "#path"},
    {"include": "#member"},
    {"include": "#constants"},
    {"include": "#self"},
    {"include": "#function-call"},
    {"include": "#block"},
    {"include": "#paren-group"},
    {"include": "#bracket-group"},
    {"include": "#operators"},
    {"include": "#punctuation"},
]}

# ---------------------------------------------------------------- comments (lexer.rs 129-152)
R["comments"] = {"patterns": [
    {"name": "comment.block" + S, "begin": r"/\*", "end": r"\*/",
     "beginCaptures": {"0": {"name": "punctuation.definition.comment.begin" + S}},
     "endCaptures": {"0": {"name": "punctuation.definition.comment.end" + S}}},
    {"name": "comment.line.double-slash" + S, "begin": "//", "end": "$",
     "beginCaptures": {"0": {"name": "punctuation.definition.comment" + S}}},
    {"name": "comment.line.number-sign" + S, "begin": "#", "end": "$",
     "beginCaptures": {"0": {"name": "punctuation.definition.comment" + S}}},
]}

# ---------------------------------------------------------------- strings (lexer.rs 166-201, 292-371)
R["strings"] = {"patterns": [{"include": "#fstring"}, {"include": "#string"}, {"include": "#escaped-quote"}]}
# \" inside an f-string interpolation is a quote (lexer.rs read_string): f"{x.in(\"m\")}".
# A backslash is not a valid token anywhere else, so this rule cannot misfire on valid code.
R["escaped-quote"] = {"name": "string.quoted.escaped" + S, "begin": r'\\(["\'])', "end": r"\\\1",
         "beginCaptures": {"0": {"name": "punctuation.definition.string.begin" + S}},
         "endCaptures": {"0": {"name": "punctuation.definition.string.end" + S}}}

R["string"] = {"patterns": [
    {"name": "string.quoted.double" + S, "begin": '"', "end": '"',
     "beginCaptures": {"0": {"name": "punctuation.definition.string.begin" + S}},
     "endCaptures": {"0": {"name": "punctuation.definition.string.end" + S}},
     "patterns": [{"include": "#escape"}]},
    # a ' directly after an identifier is a Hehner prime, not a quote (lexer.rs 180-183)
    {"name": "string.quoted.single" + S, "begin": NB + "'", "end": "'",
     "beginCaptures": {"0": {"name": "punctuation.definition.string.begin" + S}},
     "endCaptures": {"0": {"name": "punctuation.definition.string.end" + S}},
     "patterns": [{"include": "#escape"}]},
]}
R["escape"] = {"patterns": [
    {"name": "constant.character.escape" + S, "match": r"\\[ntr0\\\"']"},
]}
R["fstring"] = {
    "name": "string.interpolated" + S,
    "begin": NB + r"(f)([\"'])", "end": r"\2",
    "beginCaptures": {"1": {"name": "storage.type.string" + S},
                      "2": {"name": "punctuation.definition.string.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.definition.string.end" + S}},
    "patterns": [
        {"name": "constant.character.escape" + S, "match": r"\\[ntr0\\\"'{}]"},
        {"name": "constant.character.escape" + S, "match": r"\{\{|\}\}"},
        {"include": "#interpolation"},
    ]}
R["interpolation"] = {
    "name": "meta.interpolation" + S, "contentName": "meta.embedded.expression" + S,
    "begin": r"\{", "end": r"\}",
    "beginCaptures": {"0": {"name": "punctuation.section.interpolation.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.interpolation.end" + S}},
    "patterns": [
        # Python-style format spec: {expr:.2f} / {n:#04x} (parser.rs split_spec)
        {"match": r"(?<!:)(:)(?!:)([^{}()\[\]\"':]*)(?=\})",
         "captures": {"1": {"name": "punctuation.separator.format-spec" + S},
                      "2": {"name": "constant.other.format-spec" + S}}},
        {"include": "#expression"},
    ]}

# ---------------------------------------------------------------- numbers & units (lexer.rs read_number, parser.rs primary/unit_bracket, units.rs parse)
R["numbers"] = {"patterns": [
    {"name": "constant.numeric.integer.hexadecimal" + S, "match": f"{NB}{HEX}"},
    {"name": "constant.numeric.integer.binary" + S, "match": f"{NB}{BIN}"},
    {"name": "constant.numeric.float.decimal" + S,
     "match": NB + r"\d[\d_]*(?:\.\d[\d_]*(?:[eE][+-]?\d[\d_]*)?|[eE][+-]?\d[\d_]*)"},
    {"name": "constant.numeric.integer.decimal" + S, "match": NB + r"\d[\d_]*"},
]}
R["unit-body"] = {"patterns": [
    {"name": "keyword.other.unit" + S, "match": ID},
    {"name": "keyword.operator.unit" + S, "match": r"[*/.·^]|-"},
    {"name": "constant.numeric.integer.decimal" + S, "match": r"\d+"},
]}
# a number glued to '[' carries a unit: 9.81[m/s^2]
R["quantity"] = {
    "name": "meta.quantity" + S,
    "begin": f"{NB}({NUM_ANY})(\\[)", "end": r"\]",
    "beginCaptures": {"1": {"patterns": [{"include": "#numbers"}]},
                      "2": {"name": "punctuation.definition.unit.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.definition.unit.end" + S}},
    "contentName": "meta.unit" + S,
    "patterns": [{"include": "#comments"}, {"include": "#unit-body"}]}

# ---------------------------------------------------------------- type annotations (parser.rs type_ann)
R["unit-type"] = {
    "name": "meta.type.unit" + S,
    "begin": r"\[", "end": r"(\])(\?)?",
    "beginCaptures": {"0": {"name": "punctuation.definition.unit.begin" + S}},
    "endCaptures": {"1": {"name": "punctuation.definition.unit.end" + S},
                    "2": {"name": "keyword.operator.optional" + S}},
    "patterns": [{"include": "#unit-body"}]}
R["type-name"] = {"patterns": [
    {"match": f"{NB}({alt(BUILTIN_TYPES)}){NE}(\\?)?",
     "captures": {"1": {"name": "support.type.primitive" + S},
                  "2": {"name": "keyword.operator.optional" + S}}},
    {"match": f"{NB}({ID}){NE}(\\?)?",
     "captures": {"1": {"name": "entity.name.type" + S},
                  "2": {"name": "keyword.operator.optional" + S}}},
]}
# `: type` / `-> type`, where the type is a name or a [unit]
for key, sep, scope in [("annotation", ":", "punctuation.separator.annotation"),
                        ("return-type", "->", "keyword.operator.arrow.return")]:
    R[key] = {"patterns": [
        {"begin": f"(?<!:)({sep})(?!:)\\s*(?=\\[)" if sep == ":" else f"({sep})\\s*(?=\\[)",
         "end": r"(?<=\])\??|(?=[^\s\[])",
         "beginCaptures": {"1": {"name": scope + S}},
         "patterns": [{"include": "#unit-type"}]},
        {"match": (f"(?<!:)({sep})(?!:)" if sep == ":" else f"({sep})") + r"\s*(" + ID + r")(?![\p{L}\p{M}\p{N}_'])(\?)?",
         "captures": {"1": {"name": scope + S},
                      "2": {"patterns": [{"include": "#type-name"}]},
                      "3": {"name": "keyword.operator.optional" + S}}},
    ]}

# ---------------------------------------------------------------- functions (parser.rs fn_rest, params)
R["function"] = {
    "name": "meta.function" + S,
    # `fn name(...)`, `def name(...)`, and anonymous `fn(...)`; signature runs to the body
    "begin": f"{NODOT}{NB}(fn|def)(?:\\s+({ID}))?{NE}\\s*(?=\\()",
    "end": r"(?=\{|\}|=>)|(?=^\s*(?:fn|def)\b)",
    "beginCaptures": {"1": {"name": "storage.type.function" + S},
                      "2": {"name": "entity.name.function" + S}},
    "patterns": [
        {"include": "#comments"},
        {"include": "#parameters"},
        {"include": "#return-type"},
        {"name": "keyword.other.contract" + S, "match": kw(["require", "ensure"])},
        {"include": "#expression"},
    ]}
R["parameters"] = {
    "name": "meta.parameters" + S,
    "begin": r"\(", "end": r"\)",
    "beginCaptures": {"0": {"name": "punctuation.definition.parameters.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.definition.parameters.end" + S}},
    "patterns": [
        {"include": "#comments"},
        {"name": "storage.modifier.mut" + S, "match": kw(["mut"])},
        {"match": r"(?:(?<=[(,])|^)\s*(?:(mut)\s+)?(self)" + NE,
         "captures": {"1": {"name": "storage.modifier.mut" + S},
                      "2": {"name": "variable.language.self" + S}}},
        {"match": r"(?:(?<=[(,])|^)\s*(?:(mut)\s+)?(" + ID + ")" + NE,
         "captures": {"1": {"name": "storage.modifier.mut" + S},
                      "2": {"name": "variable.parameter" + S}}},
        {"include": "#annotation"},
        {"name": "keyword.operator.assignment" + S, "match": r"=(?![=>])"},
        {"name": "punctuation.separator.parameters" + S, "match": ","},
        {"include": "#expression"},
    ]}
R["lambda"] = {"patterns": [
    # |a, b| expr  and  || expr  (parser.rs primary, Sym("|")/Sym("||")), in argument / value position
    {"match": r"(?:(?<=[(,=])|(?<=\|>)|(?<=return))\s*(\|)\s*((?:" + ID + r"\s*,\s*)*" + ID + r")?\s*(\|)(?!\|)",
     "captures": {"1": {"name": "punctuation.definition.parameters.begin" + S},
                  "2": {"patterns": [{"name": "variable.parameter" + S, "match": ID},
                                     {"name": "punctuation.separator.parameters" + S, "match": ","}]},
                  "3": {"name": "punctuation.definition.parameters.end" + S}}},
    {"match": r"(?:(?<=[(,=])|(?<=\|>)|(?<=return))\s*(\|\|)",
     "captures": {"1": {"name": "punctuation.definition.parameters" + S}}},
]}

# ---------------------------------------------------------------- struct (parser.rs struct_rest)
R["struct"] = {
    "name": "meta.struct" + S,
    "begin": f"{NODOT}{NB}(struct)\\s+({ID})(?:\\s+(impl)\\s+({ID}(?:\\s*,\\s*{ID})*))?",
    "end": r"(?<=\})",
    "beginCaptures": {"1": {"name": "storage.type.struct" + S},
                      "2": {"name": "entity.name.type.struct" + S},
                      "3": {"name": "storage.modifier.implements" + S},
                      "4": {"patterns": [{"name": "entity.other.inherited-class" + S, "match": ID},
                                         {"name": "punctuation.separator.comma" + S, "match": ","}]}},
    "patterns": [{"include": "#comments"}, {"include": "#struct-body"}]}
R["struct-body"] = {
    "begin": r"\{", "end": r"\}",
    "beginCaptures": {"0": {"name": "punctuation.section.struct.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.struct.end" + S}},
    "patterns": [
        {"include": "#comments"},
        {"include": "#function"},
        {"include": "#block"},
        {"name": "keyword.other.contract" + S, "match": kw(["invariant"])},
        {"match": r"(?:^|(?<=[{;,]))\s*(" + ID + r")(?![\p{L}\p{M}\p{N}_'])(?=\s*(?::(?!:)|=(?!=)|[;,}]|$|#|//))",
         "captures": {"1": {"name": "variable.other.member" + S}}},
        {"include": "#annotation"},
        {"include": "#expression"},
    ]}

# ---------------------------------------------------------------- interface (parser.rs interface_rest)
R["interface"] = {
    "match": f"{NODOT}{NB}(interface)\\s+({ID})(?:\\s*(:)\\s*({ID}(?:\\s*,\\s*{ID})*))?",
    "captures": {"1": {"name": "storage.type.interface" + S},
                 "2": {"name": "entity.name.type.interface" + S},
                 "3": {"name": "punctuation.separator.inheritance" + S},
                 "4": {"patterns": [{"name": "entity.other.inherited-class" + S, "match": ID},
                                    {"name": "punctuation.separator.comma" + S, "match": ","}]}}}

# ---------------------------------------------------------------- state machines (parser.rs machine_rest, transition)
R["machine"] = {
    "name": "meta.machine" + S,
    "begin": f"{NODOT}{NB}(machine)\\s+({ID})",
    "end": r"(?<=\})",
    "beginCaptures": {"1": {"name": "storage.type.machine" + S},
                      "2": {"name": "entity.name.type.machine" + S}},
    "patterns": [{"include": "#comments"}, {"include": "#parameters"}, {"include": "#machine-body"}]}
R["machine-body"] = {
    "begin": r"\{", "end": r"\}",
    "beginCaptures": {"0": {"name": "punctuation.section.machine.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.machine.end" + S}},
    "patterns": [{"include": "#comments"}, {"include": "#state"}, {"include": "#transition"}]}
R["state"] = {
    "name": "meta.state" + S,
    "begin": f"{NB}(state)\\s+({ID})",
    "end": r"(?<=\})",
    "beginCaptures": {"1": {"name": "keyword.other.state" + S},
                      "2": {"name": "entity.name.type.state" + S}},
    "patterns": [{"include": "#comments"}, {"include": "#state-body"}]}
R["state-body"] = {
    "begin": r"\{", "end": r"\}",
    "beginCaptures": {"0": {"name": "punctuation.section.state.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.state.end" + S}},
    "patterns": [
        {"include": "#comments"},
        {"name": "keyword.other.hook" + S, "match": f"{NB}(?:enter|exit){NE}(?=\\s*\\{{)"},
        {"include": "#transition"},
        {"include": "#block"},
    ]}
R["transition"] = {
    "name": "meta.transition" + S,
    "begin": f"{NB}(on)\\s+({ID})",
    "end": r"(?<=\})|(?=^\s*(?:on|state|enter|exit)\b|\})|(?<=[\p{L}\p{M}\p{N}_])\s*$",
    "beginCaptures": {"1": {"name": "keyword.other.on" + S},
                      "2": {"name": "entity.name.function.event" + S}},
    "patterns": [
        {"include": "#comments"},
        {"begin": r"\G\s*(\()", "end": r"\)",
         "beginCaptures": {"1": {"name": "punctuation.definition.parameters.begin" + S}},
         "endCaptures": {"0": {"name": "punctuation.definition.parameters.end" + S}},
         "patterns": [{"name": "variable.parameter" + S, "match": ID},
                      {"name": "punctuation.separator.parameters" + S, "match": ","}]},
        {"match": f"(=>)\\s*({ID})",
         "captures": {"1": {"name": "keyword.operator.transition" + S},
                      "2": {"name": "entity.name.type.state" + S}}},
        {"include": "#block"},
        {"include": "#expression"},
    ]}

# ---------------------------------------------------------------- `after T within D ensure R [else {..}]` (parser.rs statement)
R["deadline"] = {
    "name": "meta.deadline" + S,
    "begin": r"^\s*(after)(?![\p{L}\p{M}\p{N}_'])(?!\s*(?:=(?!=)|\+=|-=|\.(?!\.)|\(|\[|,|$))",
    "end": r"(?=\{)|$",
    "beginCaptures": {"1": {"name": "keyword.control.temporal" + S}},
    "patterns": [
        {"name": "keyword.control.temporal" + S, "match": kw(["within"])},
        {"include": "#expression"},
    ]}

# ---------------------------------------------------------------- modules (parser.rs import / from / use)
R["import"] = {"patterns": [
    {"match": r"^\s*(from)(?=\s*[\"'])", "captures": {"1": {"name": "keyword.control.import" + S}}},
    {"match": r"(?<=[\"'])\s*(as)\s+(" + ID + ")" + NE,
     "captures": {"1": {"name": "keyword.control.import" + S},
                  "2": {"name": "entity.name.namespace" + S}}},
]}
R["use"] = {
    "match": f"{NODOT}{NB}(use)\\s+({ID}(?:\\s*::\\s*(?:{ID}|\\*))*)",
    "captures": {"1": {"name": "keyword.control.import" + S},
                 "2": {"patterns": [{"name": "punctuation.separator.namespace" + S, "match": "::"},
                                    {"name": "keyword.operator.wildcard" + S, "match": r"\*"},
                                    {"name": "entity.name.namespace" + S, "match": ID}]}}}

# ---------------------------------------------------------------- let / const (parser.rs statement)
R["declaration"] = {"patterns": [
    {"match": f"{NODOT}{NB}(const)\\s+(?:(mut)\\s+)?({ID}(?:\\s*,\\s*{ID})*)",
     "captures": {"1": {"name": "storage.type.const" + S},
                  "2": {"name": "storage.modifier.mut" + S},
                  "3": {"patterns": [{"name": "variable.other.constant" + S, "match": ID},
                                     {"name": "punctuation.separator.comma" + S, "match": ","}]}}},
    {"match": f"{NODOT}{NB}(let)\\s+(?:(mut)\\s+)?({ID}(?:\\s*,\\s*{ID})*)",
     "captures": {"1": {"name": "storage.type.let" + S},
                  "2": {"name": "storage.modifier.mut" + S},
                  "3": {"patterns": [{"name": "variable.other.declaration" + S, "match": ID},
                                     {"name": "punctuation.separator.comma" + S, "match": ","}]}}},
]}
R["define-macro"] = {
    "match": f"{NB}(define_macro)\\s*(!)\\s*(\\()\\s*({ID})",
    "captures": {"1": {"name": "support.function.macro" + S},
                 "2": {"name": "punctuation.definition.macro" + S},
                 "3": {"name": "punctuation.section.arguments.begin" + S},
                 "4": {"name": "entity.name.function.macro" + S}}}
R["catch"] = {
    "match": f"{NODOT}{NB}(catch)\\s+({ID}){NE}",
    "captures": {"1": {"name": "keyword.control.exception" + S},
                 "2": {"name": "variable.parameter.exception" + S}}}

# ---------------------------------------------------------------- keywords (lexer.rs KEYWORDS)
R["keywords"] = {"patterns": [
    {"name": "keyword.control.conditional" + S, "match": kw(["if", "elif", "else", "match"])},
    {"name": "keyword.control.loop" + S, "match": kw(["while", "for", "loop", "break", "continue"])},
    {"name": "keyword.control.flow" + S, "match": kw(["return", "spawn", "await"])},
    {"name": "keyword.control.exception" + S, "match": kw(["try", "catch"])},
    {"name": "keyword.control.import" + S, "match": kw(["import", "use"])},
    {"name": "keyword.control.temporal" + S, "match": kw(["when", "always"])},
    {"name": "keyword.other.contract" + S, "match": kw(["require", "ensure", "invariant", "assert"])},
    {"name": "keyword.operator.logical" + S, "match": kw(["and", "or", "not"])},
    {"name": "keyword.operator.membership" + S, "match": kw(["in"])},
    {"name": "storage.type" + S, "match": kw(["let", "const", "fn", "def", "struct", "interface", "machine"])},
    {"name": "storage.modifier" + S, "match": kw(["mut", "impl"])},
    {"name": "constant.language.boolean" + S, "match": kw(["true", "false"])},
    {"name": "constant.language.nil" + S, "match": kw(["nil"])},
]}

R["primed"] = {"patterns": [
    # Hehner primes: post-state values in ensure clauses; result' is the return value (lexer.rs 180-183)
    {"name": "variable.language.result" + S, "match": f"{NODOT}{NB}result'"},
    {"name": "variable.other.primed" + S, "match": f"{NODOT}{NB}{ID}'"},
]}
R["self"] = {"name": "variable.language.self" + S, "match": f"{NODOT}{NB}self{NE}"}
R["constants"] = {"patterns": [
    {"name": "support.constant" + S, "match": f"{NODOT}{NB}{alt(BUILTIN_CONSTS)}{NE}"},
    {"name": "variable.other.constant" + S, "match": f"{NODOT}{NB}\\p{{Lu}}[\\p{{Lu}}\\p{{N}}_]*{NE}(?!\\s*\\()"},
]}
R["macro-call"] = {
    # name!(...) (parser.rs primary): builtin or define_macro! macros
    "match": f"{NODOT}{NB}(?:({alt(BUILTIN_MACROS)})|({ID}))\\s*(!)(?=\\s*\\()",
    "captures": {"1": {"name": "support.function.macro" + S},
                 "2": {"name": "entity.name.function.macro" + S},
                 "3": {"name": "punctuation.definition.macro" + S}}}
R["path"] = {
    # Module::member (parser.rs primary, Expr::Path)
    "match": f"{NB}({ID})\\s*(::)\\s*({ID})",
    "captures": {"1": {"name": "entity.name.namespace" + S},
                 "2": {"name": "punctuation.separator.namespace" + S},
                 "3": {"name": "entity.name.function" + S}}}
R["member"] = {"patterns": [
    {"match": f"(?<!\\.)(\\.)(?!\\.)\\s*({ID}'?)(?=\\s*\\()",
     "captures": {"1": {"name": "punctuation.accessor" + S},
                  "2": {"name": "entity.name.function.member" + S}}},
    {"match": f"(?<!\\.)(\\.)(?!\\.)\\s*(?:({ID}'?)|(\\d+))",
     "captures": {"1": {"name": "punctuation.accessor" + S},
                  "2": {"name": "variable.other.property" + S},
                  "3": {"name": "constant.numeric.integer.decimal" + S}}},
]}
R["function-call"] = {"patterns": [
    {"match": f"{NODOT}{NB}({alt(BUILTIN_FNS)})(?=\\()",
     "captures": {"1": {"name": "support.function.builtin" + S}}},
    {"match": f"{NODOT}{NB}({ID})(?=\\()",
     "captures": {"1": {"name": "entity.name.function" + S}}},
]}

R["block"] = {
    "name": "meta.block" + S,
    "begin": r"\{", "end": r"\}",
    "beginCaptures": {"0": {"name": "punctuation.section.block.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.block.end" + S}},
    "patterns": [
        # dict-literal key: {port: "/dev/tty0"}
        {"match": r"(?:^|(?<=[{,]))\s*(" + ID + r")(?![\p{L}\p{M}\p{N}_'])\s*(:)(?!:)",
         "captures": {"1": {"name": "variable.other.key" + S},
                        "2": {"name": "punctuation.separator.key-value" + S}}},
        {"include": "#statements"},
    ]}
R["paren-group"] = {
    "begin": r"\(", "end": r"\)",
    "beginCaptures": {"0": {"name": "punctuation.section.parens.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.parens.end" + S}},
    "patterns": [
        # keyword argument: f(x, speed: 3) (parser.rs args)
        {"match": r"(?:^|(?<=[(,]))\s*(" + ID + r")(?![\p{L}\p{M}\p{N}_'])\s*(:)(?!:)",
         "captures": {"1": {"name": "variable.parameter.named" + S},
                      "2": {"name": "punctuation.separator.key-value" + S}}},
        {"include": "#expression"},
    ]}
R["bracket-group"] = {
    "begin": r"\[", "end": r"\]",
    "beginCaptures": {"0": {"name": "punctuation.section.brackets.begin" + S}},
    "endCaptures": {"0": {"name": "punctuation.section.brackets.end" + S}},
    "patterns": [{"include": "#expression"}]}

# ---------------------------------------------------------------- operators (lexer.rs SYMBOLS, parser.rs precedence)
R["operators"] = {"patterns": [
    {"name": "keyword.operator.pipe" + S, "match": r"\|>"},
    {"name": "keyword.operator.range" + S, "match": r"\.\.=?"},
    {"name": "keyword.operator.arrow" + S, "match": r"=>|->"},
    {"name": "keyword.operator.comparison" + S, "match": r"==|!=|<=|>=|<(?!<)|>(?!>)"},
    {"name": "keyword.operator.assignment.compound" + S, "match": r"[+\-*/%]="},
    {"name": "keyword.operator.assignment" + S, "match": r"="},
    {"name": "keyword.operator.logical" + S, "match": r"&&|\|\||!"},
    {"name": "keyword.operator.bitwise.shift" + S, "match": r"<<|>>"},
    {"name": "keyword.operator.arithmetic" + S, "match": r"\*\*|[+\-*/%]"},
    {"name": "keyword.operator.bitwise" + S, "match": r"[&|^~]"},
    {"name": "keyword.operator.optional" + S, "match": r"\?"},
]}
R["punctuation"] = {"patterns": [
    {"name": "punctuation.separator.namespace" + S, "match": "::"},
    {"name": "punctuation.separator.comma" + S, "match": ","},
    {"name": "punctuation.terminator.statement" + S, "match": ";"},
    {"name": "punctuation.separator.colon" + S, "match": ":"},
    {"name": "punctuation.accessor" + S, "match": r"\."},
    {"name": "punctuation.section.brackets.end" + S, "match": r"\]"},
    {"name": "punctuation.section.parens.end" + S, "match": r"\)"},
]}

json.dump(g, open(sys.argv[1], "w"), indent=2, ensure_ascii=False)
open(sys.argv[1], "a").write("\n")
