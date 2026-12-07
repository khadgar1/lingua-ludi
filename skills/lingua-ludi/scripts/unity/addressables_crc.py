#!/usr/bin/env python3
"""
addressables_crc.py: turn off the CRC check for the Unity bundles you replace.

Unity Addressables can store a CRC for each bundle in catalog.json (inside
"m_ExtraDataString", base64 of UTF-16 JSON). A modified bundle fails that
check. This script sets the CRC of the chosen bundles to 0, which means
"do not check". The removed digits become spaces, which JSON allows, so every
offset inside the catalog stays the same; only that base64 string changes and
the rest of the file is copied byte for byte.

Choose bundles by their ORIGINAL file (matched by size in the catalog) with
--bundle, or by CRC value with --crc. Use --list first to see the entries.
The input catalog is never modified: the result goes to --out.
Binary catalogs (catalog.bin, newer Addressables) are not supported.
Standard library only. No network.

Examples:
    python3 addressables_crc.py --catalog original/aa/catalog.json --list
    python3 addressables_crc.py --catalog original/aa/catalog.json --bundle "original/aa/StandaloneOSX/x.bundle" --out build/catalog.json
    python3 addressables_crc.py --catalog original/aa/catalog.json --crc 755862459 --out build/catalog.json
"""
import argparse
import base64
import json
import os
import re
import sys

ENTRY_RE = re.compile(r'\{[^{}]*"m_Crc":(\d+)[^{}]*\}')


def entries(decoded):
    """Return a list of (crc, size, bundle_name) for every bundle entry."""
    out = []
    for m in ENTRY_RE.finditer(decoded):
        block = m.group(0)
        size = re.search(r'"m_BundleSize":(\d+)', block)
        name = re.search(r'"m_BundleName":"([^"]*)"', block)
        out.append((m.group(1), int(size.group(1)) if size else None, name.group(1) if name else "?"))
    return out


def main():
    p = argparse.ArgumentParser(description="Disable the CRC check of replaced bundles in an Addressables catalog.")
    p.add_argument("--catalog", required=True, help="original catalog.json")
    p.add_argument("--list", action="store_true", help="list bundle entries with a CRC and stop")
    p.add_argument("--bundle", action="append", default=[], help="original bundle file to disable (repeatable)")
    p.add_argument("--crc", action="append", default=[], help="CRC value to disable (repeatable)")
    p.add_argument("--out", help="where to write the patched catalog")
    args = p.parse_args()

    if args.catalog.endswith(".bin"):
        sys.exit("Binary catalogs are not supported by this script.")
    text = open(args.catalog, encoding="utf-8").read()
    try:
        old_b64 = json.loads(text)["m_ExtraDataString"]
    except (KeyError, json.JSONDecodeError):
        sys.exit("No m_ExtraDataString found: this catalog has a different format. Stopping.")
    raw = base64.b64decode(old_b64)
    decoded = raw.decode("utf-16-le", errors="replace")
    found = entries(decoded)

    if args.list:
        with_crc = [e for e in found if e[0] != "0"]
        print(f"{len(found)} bundle entries, {len(with_crc)} with a CRC check:")
        for crc, size, name in with_crc:
            print(f"  crc {crc:>12}  size {size}  bundle {name}")
        return

    crcs = list(args.crc)
    for path in args.bundle:
        size = os.path.getsize(path)
        match = [e for e in found if e[1] == size]
        if len(match) != 1:
            sys.exit(f"{path}: {len(match)} catalog entries with size {size}, expected 1. Use --crc instead.")
        if match[0][0] == "0":
            print(f"{path}: no CRC check in the catalog, nothing to do for it.")
            continue
        crcs.append(match[0][0])
    if not crcs:
        sys.exit("Nothing to disable.")
    if not args.out:
        sys.exit("--out is required to write the patched catalog.")

    for crc in crcs:
        old = f'"m_Crc":{crc}'.encode("utf-16-le")
        new = ('"m_Crc":0' + " " * (len(crc) - 1)).encode("utf-16-le")
        n = raw.count(old)
        if n != 1:
            sys.exit(f"CRC {crc} found {n} times, expected 1. Stopping without writing.")
        raw = raw.replace(old, new)
        print(f"CRC {crc} disabled")

    new_b64 = base64.b64encode(raw).decode("ascii")
    if len(new_b64) != len(old_b64) or text.count(old_b64) != 1:
        sys.exit("Unexpected catalog layout. Stopping without writing.")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text.replace(old_b64, new_b64))
    print(f"Written {args.out}. Install it together with the modified bundles, after backup.py backup.")


if __name__ == "__main__":
    main()
