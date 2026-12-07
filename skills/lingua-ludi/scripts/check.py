#!/usr/bin/env python3
"""
check.py: compare source and translation and report what can break a game.

ERRORS (must be fixed before building):
  missing / extra ids, empty translation of a non empty source,
  placeholders or variables that differ ({0}, {name}, %s, %1$d, $VAR$, ${x}, {{x}}),
  (inline plurals such as {{album|albums}} or {{n:album|albums}} are translated:
  only their presence and variable name are compared, not the word forms),
  angle bracket tags that differ (<b>, </color>, <br/>),
  different number of line breaks (real ones or written as \\n).

WARNINGS (look at them, they are not always wrong):
  square bracket tags that differ ([color=red], [b]); some games use brackets for plain text,
  leading or trailing spaces that differ (they matter when the engine glues strings),
  translation identical to the source (fine for names, suspicious for sentences),
  glossary term in the source without its approved rendering in the translation
  (tag names, attributes and placeholder names are ignored; homonyms are expected here: "Jump" the
  mechanic and "Jump to" the menu command look the same to a script),
  translation much longer than the source (risk of overflowing the interface),
  in strings with explicit line breaks, a line longer than the longest line of
  the source (many text boxes do not wrap by themselves),
  with --short-extra N: short strings (up to 20 characters) that grew by N
  characters or more (for tight interfaces where the ratio says too little).

Optional field "placeholder_source" in the source file: for text the original shows
through its key, the text of another language that defines placeholders. When
present, placeholders are compared with it instead of with "source".

Glossary format (GLOSSARY.md), one term per line:
  - source term => rendering
  - source term => rendering | other accepted form   (accepted forms separated by " | ")
Text after two spaces and an opening parenthesis is treated as a note.

Read only. Exit code 1 if there are errors, 0 otherwise. No network.

Example:
    python3 check.py --source extract/strings.jsonl --target build/merged.jsonl --glossary GLOSSARY.md
"""
import argparse
import json
import re
import sys
from collections import Counter

# Things that must survive translation unchanged. Order matters: longer forms first.
PLACEHOLDER_RE = re.compile(
    r"\{\{[^{}]*\}\}"                              # {{name}}
    r"|\$\{[^}]+\}"                                # ${name}
    r"|\{[^{}\s]*\}"                               # {0} {name} {0:N2}
    r"|%%"                                         # literal percent in printf strings
    r"|%(?:\d+\$)?[-+#0]*\d*(?:\.\d+)?[sdifuxXeEgGc@]"  # %s %d %1$s %.2f (no space flag: avoids "50% di")
    r"|\$[A-Za-z_][A-Za-z0-9_]*\$"                # $NAME$
)
ANGLE_TAG_RE = re.compile(r"</?[A-Za-z][^<>]*>")
TAG_ATTR_RE = re.compile(r"<[^<>]*>|\[[^\[\]]*=[^\[\]]*\]")


def placeholders(text):
    """Placeholders in text. A printf form with the '-' flag directly followed by a
    letter ("%-figure") is ordinary text, not a placeholder."""
    out = []
    for m in PLACEHOLDER_RE.finditer(text):
        tok = m.group(0)
        nxt = text[m.end():m.end() + 1]
        if tok.startswith("%-") and nxt.isalpha():
            continue
        if tok.startswith("{{") and "|" in tok:
            # Inline plural: the forms are translated, the variable name is not.
            inner = tok[2:-2]
            head = inner.split("|", 1)[0]
            var = head.split(":", 1)[0].strip() if ":" in head else ""
            tok = "{{" + var + ":plural}}"
        out.append(tok)
    return out


def without_tags(text):
    """Text with tags removed, so tag names and attributes (<color=honor>) are not
    mistaken for words to translate."""
    return TAG_ATTR_RE.sub(" ", text)


def plain(text):
    """Text without tags and placeholders, for the glossary check: "${coins}" is a
    variable name, not the word "coins"."""
    return PLACEHOLDER_RE.sub(" ", without_tags(text))
SQUARE_TAG_RE = re.compile(r"\[/?[A-Za-z][^\[\]]*\]")


def read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                sys.exit(f"{path}, line {n}: not valid JSON ({e})")
    return rows


def read_glossary(path):
    """Return a list of (source_term, [accepted renderings])."""
    terms = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("- ") or "=>" not in line:
                continue
            left, right = line[2:].split("=>", 1)
            right = re.split(r"\s{2,}\(", right)[0]
            forms = [x.strip() for x in right.split("|") if x.strip()]
            if left.strip() and forms:
                terms.append((left.strip(), forms))
    return terms


def line_breaks(text):
    return text.count("\n") + text.count("\\n")


def lines(text):
    return re.split(r"\n|\\n", text)


def edges(text):
    lead = len(text) - len(text.lstrip())
    trail = len(text) - len(text.rstrip())
    return text[:lead], text[len(text) - trail:] if trail else ""


def main():
    p = argparse.ArgumentParser(description="Check a translation against its source.")
    p.add_argument("--source", required=True, help="JSONL with id and source")
    p.add_argument("--target", required=True, help="JSONL with id and target")
    p.add_argument("--glossary", help="GLOSSARY.md (optional)")
    p.add_argument("--max-length-ratio", type=float, default=1.6,
                   help="warn when target is longer than source times this (default 1.6)")
    p.add_argument("--line-ratio", type=float, default=1.0,
                   help="in multi-line strings, warn when a line is longer than the longest source line times this (default 1.0)")
    p.add_argument("--short-extra", type=int, default=0,
                   help="warn when a source of up to 20 chars grows by this many chars or more (default 0: off)")
    p.add_argument("--show", type=int, default=40, help="max lines shown per category (default 40)")
    args = p.parse_args()

    src_rows = read_jsonl(args.source)
    src = {r["id"]: str(r.get("source", "")) for r in src_rows}
    # Text whose placeholders are the reference, when it is not the source itself.
    ph_ref = {r["id"]: str(r["placeholder_source"]) for r in src_rows if r.get("placeholder_source")}
    tgt = {r["id"]: str(r.get("target", "")) for r in read_jsonl(args.target)}
    glossary = read_glossary(args.glossary) if args.glossary else []
    gloss_res = [(re.compile(r"(?<!\w)" + re.escape(t) + r"(?!\w)", re.IGNORECASE), t, forms)
                 for t, forms in glossary]

    errors, warnings = {}, {}

    def add(bucket, kind, msg):
        bucket.setdefault(kind, []).append(msg)

    for i in src:
        if i not in tgt:
            add(errors, "missing id", i)
    for i in tgt:
        if i not in src:
            add(errors, "extra id", i)

    for i, s in src.items():
        if i not in tgt:
            continue
        t = tgt[i]
        if s.strip() and not t.strip():
            add(errors, "empty translation", i)
            continue
        ref = ph_ref.get(i, s)
        if Counter(placeholders(ref)) != Counter(placeholders(t)):
            add(errors, "placeholders differ", f"{i}\n      src: {ref}\n      tgt: {t}")
        if Counter(ANGLE_TAG_RE.findall(s)) != Counter(ANGLE_TAG_RE.findall(t)):
            add(errors, "tags differ", f"{i}\n      src: {s}\n      tgt: {t}")
        if line_breaks(s) != line_breaks(t):
            add(errors, "line breaks differ", f"{i}  ({line_breaks(s)} vs {line_breaks(t)})")
        if Counter(SQUARE_TAG_RE.findall(s)) != Counter(SQUARE_TAG_RE.findall(t)):
            add(warnings, "square bracket tags differ", f"{i}\n      src: {s}\n      tgt: {t}")
        if edges(s) != edges(t):
            add(warnings, "edge spaces differ", f"{i}  src={s!r}  tgt={t!r}")
        if t == s and len(s.split()) >= 3:
            add(warnings, "identical to source", f"{i}: {s}")
        for rx, term, forms in gloss_res:
            if rx.search(plain(s)) and not any(f.lower() in t.lower() for f in forms):
                add(warnings, "glossary term not applied",
                    f"{i}: '{term}' should be {' / '.join(forms)}\n      tgt: {t}")
        if line_breaks(s) > 0:
            limit = max(len(l) for l in lines(s)) * args.line_ratio
            longest = max(len(l) for l in lines(t))
            if longest > limit:
                add(warnings, "line longer than in the source",
                    f"{i}  (longest line {longest} chars, source {int(limit)})")
        if args.short_extra and len(s) <= 20 and len(t) - len(s) >= args.short_extra:
            add(warnings, "short string grew", f"{i}  ({s!r} -> {t!r})")
        if len(s) > 10 and len(t) > len(s) * args.max_length_ratio:
            add(warnings, "much longer than source", f"{i}  ({len(s)} -> {len(t)} chars)")

    def report(title, bucket):
        for kind, items in bucket.items():
            print(f"\n{title} · {kind}: {len(items)}")
            for m in items[: args.show]:
                print(f"  {m}")
            if len(items) > args.show:
                print(f"  ... and {len(items) - args.show} more")

    report("ERROR", errors)
    report("WARNING", warnings)
    n_err = sum(len(v) for v in errors.values())
    n_warn = sum(len(v) for v in warnings.values())
    print(f"\nChecked {len(src)} strings: {n_err} errors, {n_warn} warnings.")
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
