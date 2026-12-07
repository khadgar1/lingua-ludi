#!/usr/bin/env python3
"""
titles.py: check that names keep the same rendering inside other strings.

Games have short strings that are proper names: abilities, items, buildings,
upgrades ("BARRIER BURN", "Althing Feast"). The same name is often quoted
inside descriptions translated by another batch, and comes out differently
("BRUCIABARRIERE" in the title, "Bruciatura della barriera" in the text).
lexicon.py does not see it, because it only compares whole short strings.

This script:
  1. takes every short source string that looks like a name (up to --max-words
     words, at least --min-chars letters, starting with a capital letter);
  2. finds the other source strings that contain that name as a whole phrase;
  3. checks that their translation contains the name's own translation;
  4. lists only the strings where it does not.

Comparison ignores case. Expect some false alarms (a description may say "it"
or use a plural form): a person decides. Read only. No network.

Example:
    python3 titles.py --source extract/strings.jsonl --target build/merged.jsonl
"""
import argparse
import json
import re
import sys
from collections import defaultdict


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


def plain(text):
    """Text without tags, for matching."""
    return re.sub(r"<[^<>]*>", " ", text)


def main():
    p = argparse.ArgumentParser(description="Check that names keep their rendering inside other strings.")
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--max-words", type=int, default=4, help="max words of a name (default 4)")
    p.add_argument("--min-chars", type=int, default=5, help="min letters of a name (default 5)")
    p.add_argument("--show", type=int, default=5, help="examples shown per name (default 5)")
    args = p.parse_args()

    src = {r["id"]: str(r.get("source", "")) for r in read_jsonl(args.source)}
    tgt = {r["id"]: str(r.get("target", "")) for r in read_jsonl(args.target)}

    # 1. candidate names: short, capitalized, and one translation only
    renders = defaultdict(set)
    for i, s in src.items():
        name = plain(s).strip()
        t = plain(tgt.get(i, "")).strip()
        if not t or len(name.split()) > args.max_words or sum(c.isalpha() for c in name) < args.min_chars:
            continue
        if not name[0].isupper():
            continue
        renders[name].add(t)
    names = {n: r.pop() for n, r in renders.items() if len(r) == 1}

    # 2-4. look for each name inside the other strings
    problems = {}
    for name, rendered in names.items():
        rx = re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.IGNORECASE)
        bad = []
        for i, s in src.items():
            body = plain(s)
            if body.strip().lower() == name.lower() or not rx.search(body):
                continue
            if rendered.lower() not in plain(tgt.get(i, "")).lower():
                bad.append(i)
        if bad:
            problems[name] = (rendered, bad)

    if not problems:
        print(f"Checked {len(names)} names: every one keeps its rendering where it is quoted.")
        return
    for name, (rendered, bad) in sorted(problems.items(), key=lambda x: -len(x[1][1])):
        print(f"\n{name}  ->  {rendered}   ({len(bad)} strings without it)")
        for i in bad[: args.show]:
            print(f"   {i}\n      src: {src[i]}\n      tgt: {tgt.get(i, '')}")
        if len(bad) > args.show:
            print(f"   ... and {len(bad) - args.show} more")
    print(f"\nChecked {len(names)} names, {len(problems)} with differences. Decide case by case, then harmonize.")


if __name__ == "__main__":
    main()
