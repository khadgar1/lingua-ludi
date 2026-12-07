#!/usr/bin/env python3
"""
concordance.py: show how a source term was translated inside full sentences.

lexicon.py only compares short strings. Key terms often live inside long
sentences, where two batches may have rendered them differently. Give this
script a source term: it lists every string whose source contains it, with
the translation next to it.

With --renderings "a|b|c" it also counts which accepted renderings appear in
each translation and lists the strings that contain none of them: those are
the ones to check by hand.

Matching is case insensitive and on whole words. Read only. No network.

Examples:
    python3 concordance.py "Assembler" --source extract/strings.jsonl --target build/merged.jsonl
    python3 concordance.py "news item" --source extract/strings.jsonl --target build/merged.jsonl --renderings "pezzo|notizia"
"""
import argparse
import json
import re
import sys
from collections import Counter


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


def main():
    p = argparse.ArgumentParser(description="Show every rendering of a source term in context.")
    p.add_argument("term", help="source term, e.g. 'Assembler'")
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--renderings", help="accepted renderings separated by |, e.g. 'pezzo|notizia'")
    p.add_argument("--limit", type=int, default=50, help="max strings printed (default 50)")
    args = p.parse_args()

    src = {r["id"]: str(r.get("source", "")) for r in read_jsonl(args.source)}
    tgt = {r["id"]: str(r.get("target", "")) for r in read_jsonl(args.target)}
    rx = re.compile(r"(?<!\w)" + re.escape(args.term) + r"(?!\w)", re.IGNORECASE)
    forms = [f.strip() for f in (args.renderings or "").split("|") if f.strip()]

    hits = [i for i, s in src.items() if rx.search(s)]
    if not hits:
        print(f"'{args.term}' does not appear in the source.")
        return

    tally, without = Counter(), []
    for i in hits:
        t = tgt.get(i, "")
        found = [f for f in forms if f.lower() in t.lower()]
        for f in found:
            tally[f] += 1
        if forms and not found:
            without.append(i)

    shown = without if forms else hits
    label = "strings with none of the accepted renderings" if forms else "strings"
    print(f"'{args.term}' appears in {len(hits)} source strings. Showing {label}:\n")
    for i in shown[: args.limit]:
        print(f"{i}\n   src: {src[i]}\n   tgt: {tgt.get(i, '')}\n")
    if len(shown) > args.limit:
        print(f"... and {len(shown) - args.limit} more (use --limit)")
    if forms:
        print("Accepted renderings found:")
        for f in forms:
            print(f"   {tally[f]:5d}  {f}")
        print(f"   {len(without):5d}  none of them")


if __name__ == "__main__":
    main()
