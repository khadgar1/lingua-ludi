#!/usr/bin/env python3
"""
backup.py: back up, verify and restore the real game files you are about to change.

Run "backup" BEFORE writing anything into the game's install folder.

  backup   copies the listed files into the backup folder and writes a
           manifest with their SHA-256 fingerprints. It refuses to overwrite
           an existing backup, so the first, original copy is never lost.
  verify   compares the files in the game folder with the manifest:
           "unchanged" means still the original, "changed" means modified
           (by us, or by a game update), "missing" means the file is gone.
           Use it after a game update: changed files must be extracted again.
  restore  copies the original files back into the game folder.

The list of files is a text file with one path per line, relative to the
game folder. Lines starting with # are ignored.

This script copies files and nothing else: no deletion, no network.

Examples:
    python3 backup.py backup  --game "/path/to/Game" --files tools/files.txt --dir backup
    python3 backup.py verify  --game "/path/to/Game" --dir backup
    python3 backup.py restore --game "/path/to/Game" --dir backup
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

MANIFEST = "manifest.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_list(path):
    with open(path, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]


def load_manifest(backup_dir):
    path = os.path.join(backup_dir, MANIFEST)
    if not os.path.exists(path):
        sys.exit(f"No backup found in {backup_dir} (missing {MANIFEST}).")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def do_backup(game, files_list, backup_dir):
    if os.path.exists(os.path.join(backup_dir, MANIFEST)):
        sys.exit(f"A backup already exists in {backup_dir}. It is kept on purpose: "
                 "it holds the original files. Use another folder only if you know why.")
    entries = {}
    for rel in read_list(files_list):
        src = os.path.join(game, rel)
        if not os.path.isfile(src):
            sys.exit(f"Not found in the game folder: {rel}")
        dst = os.path.join(backup_dir, "files", rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        entries[rel] = sha256(src)
        print(f"backed up  {rel}")
    os.makedirs(backup_dir, exist_ok=True)
    with open(os.path.join(backup_dir, MANIFEST), "w", encoding="utf-8") as f:
        json.dump({"game": os.path.abspath(game), "files": entries}, f, indent=2)
    print(f"Done: {len(entries)} files in {backup_dir}")


def do_verify(game, backup_dir):
    manifest = load_manifest(backup_dir)
    changed = 0
    for rel, digest in manifest["files"].items():
        path = os.path.join(game, rel)
        if not os.path.isfile(path):
            print(f"missing    {rel}")
            changed += 1
        elif sha256(path) == digest:
            print(f"unchanged  {rel}")
        else:
            print(f"changed    {rel}")
            changed += 1
    print(f"{changed} of {len(manifest['files'])} files differ from the original backup.")


def do_restore(game, backup_dir):
    manifest = load_manifest(backup_dir)
    for rel, digest in manifest["files"].items():
        src = os.path.join(backup_dir, "files", rel)
        if sha256(src) != digest:
            sys.exit(f"The backup copy of {rel} does not match its fingerprint. Stopping, nothing restored after this file.")
        dst = os.path.join(game, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        print(f"restored   {rel}")
    print("Done. If the game was updated after the backup, prefer the store's 'verify files' feature instead.")


def main():
    p = argparse.ArgumentParser(description="Back up, verify and restore game files.")
    p.add_argument("action", choices=["backup", "verify", "restore"])
    p.add_argument("--game", required=True, help="game install folder")
    p.add_argument("--dir", default="backup", help="backup folder (default: backup)")
    p.add_argument("--files", help="text file listing the files to back up (backup only)")
    args = p.parse_args()

    if args.action == "backup":
        if not args.files:
            sys.exit("backup needs --files")
        do_backup(args.game, args.files, args.dir)
    elif args.action == "verify":
        do_verify(args.game, args.dir)
    else:
        do_restore(args.game, args.dir)


if __name__ == "__main__":
    main()
