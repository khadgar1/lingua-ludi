# 6. Versions and fixes

## Versions

Use three numbers, `MAJOR.MINOR.PATCH`:

- PATCH for fixes reported from play (1.0.1, 1.0.2);
- MINOR for new translated content, such as a DLC or a new game update (1.1.0);
- MAJOR when you redo something deeply, for example a glossary overhaul (2.0.0).

Record every version in `CHANGELOG.md`: what changed, which ids, who reported it.

If only the documentation changes (a README, install instructions) and the translation is identical, do not bump the version: fix the certified package in place, keep its name, and note it in `CHANGELOG.md`.

## One certified package

```
python3 scripts/package.py --build build --dist dist --name <game>-<lang> --version 1.0.1 --replace
```

`dist/` holds exactly one package: the latest one that passed `check.py` and was tested in game. `--replace` removes the previous package in the same step. Old packages lying around get sent by mistake. History lives in `CHANGELOG.md` and, if the user wants, in git, not in a pile of zips.

## Fixing from screenshots

This is the loop that turns a good translation into a finished one, and it runs for as long as someone plays.

1. The player sends a screenshot and says what is wrong.
2. Before looking for the error in the translation, check whether the original has the same defect (on one game the engine dropped a leading space in every language, English included). If so, work around it in the translation and say so in `CHANGELOG.md`.
3. Read the text in the screenshot. Use `find.py` with a distinctive piece of it:

   ```
   python3 scripts/find.py "per 30 monete" --source extract/strings.jsonl --target build/merged.jsonl
   ```

   It searches both source and translation, tolerates small differences, and prints the matching ids.
4. If nothing matches, the sentence is probably composed at runtime. Search for each fragment separately and fix them as a set.
5. Fix the translated batch, not the build. Rerun `merge.py` and `check.py`.
6. Rebuild, test the exact screen again, bump PATCH, update `CHANGELOG.md` and `STATE.md`, package with `--replace`.

## Game updates

What an update does depends on how the translation is applied:

- **A mod that adds a language through the game's own system**: at worst, new or changed strings show in the original language. Extract again, translate the difference, update the mod.
- **A patch, or a mod that replaces files or hooks code**: the update can remove the translation, remove only part of it, or leave a mix of patched old files and new original ones. A mix can show wrong text or stop the game from starting.

For the second case, the sequence to give the person:

1. If anything looks wrong after an update, verify the game files through the store first (on Steam: Properties, Installed files, Verify integrity). Everything goes back to the original.
2. Run `backup.py verify`: changed files must be extracted again, and the old backup no longer matches the new originals, so take a new one.
3. Compare the new `strings.jsonl` with the old one: new ids need translating, changed sources need checking, removed ids can be dropped. Translate only the difference.
4. Rebuild, install, test the screens touched by the update, bump MINOR (or PATCH if no text changed), package with `--replace`.

Counted patches to the code (see the engine notes) fail on their own when the update changed the code under them: that is the signal to look at them again, not an error to force through.

Say all this in the README and on the mod page in plain words. Fan translators of heavily modded games live with it, and players accept it when they are told from the start.
