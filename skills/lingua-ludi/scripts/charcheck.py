#!/usr/bin/env python3
"""
charcheck.py: find letters the translation needs that the game may not have.

Games ship fonts with the characters their own languages use. If the target
language needs a letter that none of them uses (for example Italian ì, Ò, Ù
in a game without Italian), the font may lack it and the game shows a blank
or a square.

This script collects every character used in the translation and compares it
with the characters used by all the texts given as reference (the languages
the game already ships). It lists the characters that appear in no reference,
with how often they are used and a few example ids.

It is a heuristic and it overflags: a font can contain more letters than its
languages use (on one tested game ò was flagged and turned out to be in the
font). Treat the list as letters to look at in the pilot, not as missing.
Confirm on the font when the engine allows it.

Reference files can be JSONL (any of the fields "source", "target", "text" is
read) or plain text. Read only. No network.

Example:
    python3 charcheck.py --target build/merged.jsonl --reference extract/all_languages.jsonl
"""
import argparse
import json
import sys
from collections import Counter, defaultdict


def texts_from(path):
    """Yield (id, text) from a JSONL file, or (line number, line) from plain text."""
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("{"):
                try:
                    r = json.loads(stripped)
                    for key in ("source", "target", "text"):
                        if key in r and r[key]:
                            yield r.get("id", n), str(r[key])
                    continue
                except json.JSONDecodeError:
                    pass
            yield n, line


def main():
    p = argparse.ArgumentParser(description="List characters the game's fonts may be missing.")
    p.add_argument("--target", required=True, help="JSONL with the translation")
    p.add_argument("--reference", required=True, action="append",
                   help="texts of the languages the game ships (repeatable)")
    p.add_argument("--include-ascii", action="store_true",
                   help="also check basic ASCII characters (skipped by default: fonts almost always have them)")
    args = p.parse_args()

    known = set()
    for ref in args.reference:
        for _, text in texts_from(ref):
            known.update(text)

    used, examples = Counter(), defaultdict(list)
    for i, text in texts_from(args.target):
        for ch in text:
            if ch.isspace() or ch in known or (ord(ch) < 128 and not args.include_ascii):
                continue
            used[ch] += 1
            if len(examples[ch]) < 3:
                examples[ch].append(str(i))

    if not used:
        print("Every character of the translation also appears in the reference texts.")
        return
    print("Characters used by the translation that appear in no reference text:\n")
    for ch, n in used.most_common():
        print(f"  {ch!r:6} U+{ord(ch):04X}  used {n} times, e.g. {', '.join(examples[ch])}")
    print("\nCheck these in the game's fonts and in the pilot. If they are missing, see the engine notes.")


if __name__ == "__main__":
    main()
