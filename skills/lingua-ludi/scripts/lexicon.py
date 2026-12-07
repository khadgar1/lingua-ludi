#!/usr/bin/env python3
"""
lexicon.py: build LEXICON.tsv and find short strings translated in different ways.

Short source strings (labels, names, buttons: up to --max-words words) tend to
repeat across the game. When they are translated differently in different
batches, the game feels inconsistent. This script:

  1. collects every short source string and all its translations;
  2. writes LEXICON.tsv with the most frequent translation for each;
  3. lists the ones with more than one translation (divergences), so a person
     can choose one and the batches can be harmonized by hand.

LEXICON.tsv columns: source, chosen target, times used, other variants.
It is generated: do not edit it by hand, edit the batches or GLOSSARY.md.
Read only on the inputs; writes only LEXICON.tsv. No network.

Example:
    python3 lexicon.py --source extract/strings.jsonl --target build/merged.jsonl --out LEXICON.tsv
"""
import argparse
import json
import sys
from collections import Counter, defaultdict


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


def clean(text):
    """Tabs and line breaks would break the TSV."""
    return text.replace("\t", " ").replace("\n", "\\n")


def main():
    p = argparse.ArgumentParser(description="Build LEXICON.tsv and list divergent translations.")
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--out", default="LEXICON.tsv")
    p.add_argument("--max-words", type=int, default=4, help="max words of a 'short' string (default 4)")
    args = p.parse_args()

    src = {r["id"]: str(r.get("source", "")) for r in read_jsonl(args.source)}
    tgt = {r["id"]: str(r.get("target", "")) for r in read_jsonl(args.target)}

    seen = defaultdict(Counter)   # normalized source -> Counter of targets
    ids = defaultdict(lambda: defaultdict(list))  # source -> target -> ids
    for i, s in src.items():
        t = tgt.get(i, "")
        key = s.strip()
        if not key or not t.strip() or len(key.split()) > args.max_words:
            continue
        seen[key][t.strip()] += 1
        ids[key][t.strip()].append(i)

    divergent = 0
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("source\ttarget\tcount\tvariants\n")
        for key in sorted(seen, key=str.lower):
            ranked = seen[key].most_common()
            chosen, count = ranked[0]
            others = " | ".join(f"{t} ({c})" for t, c in ranked[1:])
            f.write(f"{clean(key)}\t{clean(chosen)}\t{count}\t{clean(others)}\n")
            if len(ranked) > 1:
                divergent += 1
                print(f"DIVERGENT  {key}")
                for t, c in ranked:
                    example = ", ".join(ids[key][t][:3])
                    print(f"     {c}x  {t}   e.g. {example}")

    print(f"\nWrote {args.out}: {len(seen)} short strings, {divergent} with more than one translation.")


if __name__ == "__main__":
    main()
