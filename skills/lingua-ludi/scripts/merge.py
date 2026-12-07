#!/usr/bin/env python3
"""
merge.py: merge translated batches into one file and report problems.

Reads every *.jsonl in the translated folder (lines with "id" and "target"),
compares them with the source, and writes one merged JSONL in source order.

Reports:
  - ids in the source that no batch translated (missing);
  - ids in the batches that do not exist in the source (extra);
  - ids translated twice with different text (conflict). The first one found
    is kept, and the conflict is listed so a person can choose.

Missing strings are written with an empty target, so check.py flags them.
Read only on the inputs; writes only the output file. No network.

Example:
    python3 merge.py --source extract/strings.jsonl --translated translated --out build/merged.jsonl
"""
import argparse
import json
import os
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


def main():
    p = argparse.ArgumentParser(description="Merge translated batches.")
    p.add_argument("--source", required=True)
    p.add_argument("--translated", required=True, help="folder with translated batch_*.jsonl")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    source = read_jsonl(args.source)
    source_ids = [r["id"] for r in source]
    source_set = set(source_ids)

    found, origin, conflicts, extra = {}, {}, [], []
    files = sorted(n for n in os.listdir(args.translated) if n.endswith(".jsonl"))
    if not files:
        sys.exit(f"No .jsonl files in {args.translated}")
    for name in files:
        for r in read_jsonl(os.path.join(args.translated, name)):
            i, t = r.get("id"), r.get("target")
            if i is None or t is None:
                print(f"WARNING {name}: a line without id or target was skipped")
                continue
            if i not in source_set:
                extra.append((name, i))
                continue
            if i in found and found[i] != t:
                conflicts.append((i, origin[i], found[i], name, t))
                continue
            found.setdefault(i, t)
            origin.setdefault(i, name)

    missing = [i for i in source_ids if i not in found]

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for i in source_ids:
            f.write(json.dumps({"id": i, "target": found.get(i, "")}, ensure_ascii=False) + "\n")

    print(f"Merged {len(found)} of {len(source_ids)} strings from {len(files)} files into {args.out}")
    for name, i in extra:
        print(f"EXTRA    {i}  (in {name}, not in source)")
    for i, f1, t1, f2, t2 in conflicts:
        print(f"CONFLICT {i}\n   {f1}: {t1}\n   {f2}: {t2}")
    for i in missing:
        print(f"MISSING  {i}")
    if missing or conflicts or extra:
        print(f"Summary: {len(missing)} missing, {len(conflicts)} conflicts, {len(extra)} extra.")
        sys.exit(1)
    print("No problems.")


if __name__ == "__main__":
    main()
