#!/usr/bin/env python3
"""
segment.py: split the normalized source text into batches of about N words.

Input:  a JSONL file (one JSON object per line) with at least "id" and "source".
        Optional "file" and "context" fields are kept.
Output: batches/batch_001.jsonl, batch_002.jsonl, ... in the output folder.

Strings from the same "file" are kept together when possible, so a translator
sees neighbouring lines. A single file larger than the batch size is split.

This script only reads the input and writes new files in the output folder.
It never touches game files and never connects to the network.

Example:
    python3 segment.py --input extract/strings.jsonl --out batches --words 5000
"""
import argparse
import json
import os
import sys


def read_jsonl(path):
    """Read a JSONL file and return a list of dicts. Stops with a clear message on bad lines."""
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


def word_count(text):
    return len(str(text).split())


def main():
    p = argparse.ArgumentParser(description="Split source strings into batches of about N words.")
    p.add_argument("--input", required=True, help="extract/strings.jsonl")
    p.add_argument("--out", required=True, help="output folder, e.g. batches")
    p.add_argument("--words", type=int, default=5000, help="target words per batch (default 5000)")
    args = p.parse_args()

    rows = read_jsonl(args.input)
    if not rows:
        sys.exit("No strings found in the input.")

    # Keep groups of the same file together, in their original order.
    groups = []
    current_file, current = object(), []
    for r in rows:
        f = r.get("file")
        if f != current_file and current:
            groups.append(current)
            current = []
        current_file = f
        current.append(r)
    if current:
        groups.append(current)

    batches, batch, words = [], [], 0
    for g in groups:
        g_words = sum(word_count(r.get("source", "")) for r in g)
        # If the whole group fits in the current batch, add it.
        if words + g_words <= args.words:
            batch.extend(g)
            words += g_words
            continue
        # Otherwise close the current batch (if any) and add the group line by line.
        for r in g:
            w = word_count(r.get("source", ""))
            if batch and words + w > args.words:
                batches.append(batch)
                batch, words = [], 0
            batch.append(r)
            words += w
    if batch:
        batches.append(batch)

    os.makedirs(args.out, exist_ok=True)
    existing = [n for n in os.listdir(args.out) if n.startswith("batch_") and n.endswith(".jsonl")]
    if existing:
        sys.exit(f"{args.out} already contains {len(existing)} batch files. "
                 "Use an empty folder so old and new batches never mix.")

    total = 0
    for i, b in enumerate(batches, 1):
        path = os.path.join(args.out, f"batch_{i:03d}.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for r in b:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        w = sum(word_count(r.get("source", "")) for r in b)
        total += w
        print(f"{path}: {len(b)} strings, {w} words")
    print(f"Done: {len(batches)} batches, {len(rows)} strings, {total} words.")


if __name__ == "__main__":
    main()
