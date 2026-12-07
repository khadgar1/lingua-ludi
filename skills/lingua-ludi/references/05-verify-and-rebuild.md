# 5. Verify and rebuild

## Automated checks

```
python3 scripts/merge.py --source extract/strings.jsonl --translated translated --out build/merged.jsonl
python3 scripts/check.py --source extract/strings.jsonl --target build/merged.jsonl --glossary GLOSSARY.md
```

`check.py` reports errors (must be fixed before building) and warnings (to look at, not always wrong):

Errors:
- missing or extra ids;
- placeholders, variables or tags that differ between source and translation;
- a different number of line breaks;
- empty translation for a non empty source.

Warnings:
- leading or trailing spaces that differ (they often matter when the engine glues fragments);
- translation identical to the source (fine for names, suspicious for sentences);
- glossary term in the source without its approved rendering in the translation;
- translation much longer than the source (risk of overflowing UI);
- a line longer than the longest line of the source, in strings with explicit line breaks. Many text boxes do not wrap by themselves: the original breaks are the space you have. Adjust with `--line-ratio` if the game's boxes have room to spare.
- with `--short-extra N`, short strings (up to 20 characters) that grew by N characters or more. Use it when the interface is tight (pixel fonts, small menus): there the files say nothing about the space, and a menu item 4 characters longer can be cut even if the ratio looks fine.

Inline plurals such as `{{album|albums}}` or `{{count:album|albums}}` are translated, not copied: `check.py` compares only their structure and the variable name. Placeholders are compared with `placeholder_source` when a string has one (text the original shows through its key). Placeholder names are never checked against the glossary.

The script exits with a non zero code if there are errors, so it can be chained.

## Rebuild

Run the game specific injector from `tools/` to write the translation into copies of the game files in `build/`. Never write directly into the install folder at this stage.

When you are not sure that the game accepts a construct (a plural with several words, a moved placeholder), run the game's own formatting function on a few translated examples instead of guessing. It takes minutes and gives a certain answer.

Some warnings are expected and are not errors: a glossary term used with another meaning ("Jump" the mechanic and "Jump to" the menu command) looks the same to a script.

## Test in game

Install with backup (`backup.py backup`, then copy `build/` files in place, or use the game's mod folder). Then play:

- main menu, options, save and load dialogs;
- the first hour of normal play;
- screens with dense text (tooltips, encyclopedias, reports);
- every place where fragments are glued together;
- a screen with dates and numbers, and the letters of the target language that the original languages do not use (`charcheck.py`).

Separate what blocks the first certified version from what can wait:

- **Blocking for 1.0**: the game starts, menus and tutorial are readable, the letters of the target language are visible, nothing important overflows.
- **Not blocking**: everything else. The person plays normally (tutorial and first phases); if nothing blocking appears, certify 1.0.0. Later problems arrive as screenshots and become 1.0.1, 1.0.2. Give at most a short "if you happen to see it, check..." list, never a list of screens to hunt for.

For engines that compose sentences at runtime, check the composed sentences on screen. A dictionary that looks correct can still produce wrong sentences once assembled. If the engine composes from fragments, keep a list of the fragments that must be translated together and test them as a set.
