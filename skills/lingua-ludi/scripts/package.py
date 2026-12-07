#!/usr/bin/env python3
"""
package.py: build the versioned package and keep only one in dist/.

Zips the content of the build folder into dist/<name>-<version>.zip, adds a
VERSION.txt, and prints the SHA-256 so you can tell versions apart.

With --replace, the previous packages with the same name in dist/ are removed
in the same step, so dist/ always holds exactly one certified package.
Without --replace, the script stops if an older package exists.

Build the package only after check.py passed and the build was tested in game.
It only writes into dist/ and, with --replace, only removes older
<name>-*.zip files there. No network.

Example:
    python3 package.py --build build/mod --dist dist --name MyGame-IT --version 1.0.1 --replace
"""
import argparse
import datetime
import glob
import hashlib
import os
import re
import sys
import zipfile


def main():
    p = argparse.ArgumentParser(description="Build one versioned package.")
    p.add_argument("--build", required=True, help="folder whose content goes in the package")
    p.add_argument("--dist", default="dist")
    p.add_argument("--name", required=True, help="e.g. MyGame-IT")
    p.add_argument("--version", required=True, help="e.g. 1.0.1")
    p.add_argument("--replace", action="store_true", help="remove the previous package(s) with this name")
    args = p.parse_args()

    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        sys.exit("Version must look like 1.0.1")
    if not os.path.isdir(args.build):
        sys.exit(f"Build folder not found: {args.build}")

    os.makedirs(args.dist, exist_ok=True)
    target = os.path.join(args.dist, f"{args.name}-{args.version}.zip")
    older = [f for f in glob.glob(os.path.join(args.dist, f"{glob.escape(args.name)}-*.zip"))
             if os.path.abspath(f) != os.path.abspath(target)]
    if os.path.exists(target):
        sys.exit(f"{target} already exists. Bump the version instead of overwriting a certified package.")
    if older and not args.replace:
        sys.exit("Older package(s) found:\n  " + "\n  ".join(older) +
                 "\nUse --replace to remove them, so only the new one remains.")

    count = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(args.build):
            for name in sorted(files):
                if name == ".DS_Store":
                    continue
                full = os.path.join(root, name)
                z.write(full, os.path.relpath(full, args.build))
                count += 1
        stamp = datetime.date.today().isoformat()
        z.writestr("VERSION.txt", f"{args.name} {args.version} ({stamp})\n")

    h = hashlib.sha256(open(target, "rb").read()).hexdigest()
    print(f"Built {target}: {count} files, sha256 {h[:16]}...")

    for f in older:
        os.remove(f)
        print(f"Removed previous package {f}")
    print("Remember: add this version to CHANGELOG.md and STATE.md.")


if __name__ == "__main__":
    main()
