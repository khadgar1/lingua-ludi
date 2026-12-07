#!/usr/bin/env python3
"""
find.py: find the string behind a piece of text seen on screen.

Give it a fragment read from a screenshot (in the translation or in the
original). It searches both source and target, first for exact matches
(case insensitive), then for close matches, and prints ids and both texts.

If nothing matches, the sentence is probably assembled by the game from
several strings: search for each piece separately.

Read only. No network.

Examples:
    python3 find.py "per 30 monete" --source extract/strings.jsonl --target build/merged.jsonl
    python3 find.py "bought" --source extract/strings.jsonl --target build/merged.jsonl --limit 20
"""
import argparse
import difflib
import json
import sys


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


def best_window_ratio(needle, hay):
    """Similarity between the needle and the best matching stretch of the haystack."""
    if not hay:
        return 0.0
    if len(hay) <= len(needle):
        return difflib.SequenceMatcher(None, needle, hay).ratio()
    m = difflib.SequenceMatcher(None, needle, hay)
    best = 0.0
    for block in m.get_matching_blocks():
        start = max(0, block.b - block.a)
        window = hay[start:start + len(needle)]
        best = max(best, difflib.SequenceMatcher(None, needle, window).ratio())
    return best


def main():
    p = argparse.ArgumentParser(description="Find strings by a fragment seen on screen.")
    p.add_argument("text", help="fragment read from the screenshot")
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--min-similarity", type=float, default=0.75)
    args = p.parse_args()

    src = {r["id"]: str(r.get("source", "")) for r in read_jsonl(args.source)}
    tgt = {r["id"]: str(r.get("target", "")) for r in read_jsonl(args.target)}
    needle = args.text.lower().strip()

    exact, close = [], []
    for i, s in src.items():
        t = tgt.get(i, "")
        if needle in t.lower() or needle in s.lower():
            exact.append(i)
            continue
        r = max(best_window_ratio(needle, t.lower()), best_window_ratio(needle, s.lower()))
        if r >= args.min_similarity:
            close.append((r, i))

    close.sort(reverse=True)
    results = [(1.0, i) for i in exact] + close
    if not results:
        print("No match. If the sentence is assembled by the game, search each piece separately.")
        sys.exit(1)
    for r, i in results[: args.limit]:
        label = "exact" if r == 1.0 else f"{r:.0%}"
        print(f"[{label}] {i}\n   src: {src[i]}\n   tgt: {tgt.get(i, '')}")
    if len(results) > args.limit:
        print(f"... {len(results) - args.limit} more, use --limit to see them")


if __name__ == "__main__":
    main()
