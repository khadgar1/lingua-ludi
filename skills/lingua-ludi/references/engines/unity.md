# Engine note: Unity

Read this when reconnaissance shows a Unity game. It collects problems already met on real games and how they were solved. Each point says how many games it was seen on: one game is a lead to verify, not a rule.

## Recognizing it

- A `<Game>_Data` folder next to the executable (Windows, Linux), or `<Game>.app/Contents/Resources/Data/` (macOS).
- Files like `globalgamemanagers`, `sharedassets0.assets`, `resources.assets`, a `Managed` folder with `.dll` files.
- `StreamingAssets/aa/` means **Addressables**: content packed in `.bundle` files listed in a `catalog.json`.

## "Unity" is a family, not one case

The same engine can keep text in very different ways. Seen so far:

- **Plain files in `StreamingAssets`** (JSON, CSV, XML): the easy case. Edit copies, no special tools.
- **Text assets inside `.assets` or bundles** (one file per language or per chapter, often key plus sentence).
- **Unity Localization package**: string tables inside Addressables bundles, one bundle per language (`localization-string-tables-<language>(<code>)_assets_all.bundle`), plus a shared bundle with the key names and a locales bundle.
- **Third party localization plugins**, for example I2 Localization: one big table with all languages, often inside `resources.assets` together with textures and models. See the I2 section below.

Identify which one before writing the extractor.

## Reading and writing bundles

UnityPy (Python, `pip install UnityPy`) reads and writes `.assets` and `.bundle` files. Pin the version you used in `STATE.md`. If it fails to import with an error about `attrs`, the system's `attrs` is too old: `pip install --user --upgrade attrs` fixed it on macOS (seen on 1 game).

Builds made with **IL2CPP** (a `GameAssembly` library and `il2cpp_data`, no `Managed/*.dll`) often carry no type tree: UnityPy cannot decode custom components automatically and their data must be read by hand from the raw bytes. Prove any hand written reader with a round trip that rewrites the file identical byte for byte.

**Known problem, seen on 1 game (Unity Localization tables).** Reading works, but writing a string table back crashes. Cause: tables using `SerializeReference` end their reference list with a null terminator (rid -2) that has no data; the reader skips it, the writer does not. Fix that worked: when saving, skip writing a value whose type node is empty, exactly as the reader does, and give the terminator an empty `data` field before saving. Always prove it with a round trip: write the table without changes and compare byte for byte with the original. A future UnityPy version may fix this: test without the fix first.

## Addressables catalog CRC

**Seen on 2 games.** `catalog.json` can store a CRC for each bundle. A modified bundle fails the check and the game silently ignores it or refuses to load. Use:

```
python3 scripts/unity/addressables_crc.py --catalog original/aa/catalog.json --list
python3 scripts/unity/addressables_crc.py --catalog original/aa/catalog.json --bundle original/aa/StandaloneOSX/<bundle you replace> --out build/catalog.json
```

It sets the CRC of that bundle to 0 ("do not check"), keeping every byte offset of the catalog identical. Newer Addressables versions may use a binary catalog (`catalog.bin`): the script does not handle it, and stops.

## Borrowing a language slot

Seen on 2 games (Unity Localization and I2), both with Polish as the borrowed slot. The general rules are in `01-reconnaissance.md`; below, what differs by system.

## Unity Localization: details

Seen on 1 game.

- **Missing entries.** The borrowed language may lack entries that the source has. Add them, copying from the source entry any flags it carries (for example the Smart String flag), or the game may show nothing or the raw text.
- **Dates and numbers.** Unity Localization formats them with the slot's culture, so dates came out in Polish. The Locale asset has an official switch: set `m_UseCustomFormatter` to 1 and `m_CustomFormatCultureCode` to the target culture (for example `it-IT`). Changing `m_LocaleName` alone does not change the menu.
- **The name in the language menu** on that game came from the locale code (`pl` shows "polski"), not from a translatable text. It could be changed by replacing the code (`pl` with `it`, same length) in three places: the Locale asset (`m_Identifier.m_Code`), every string table of the slot (`m_LocaleId.m_Code`), and the catalog keys and label (`<Table>_pl`, `Locale-pl`). Keep the version with the old code as a fallback until the person confirms in game.
- **Word lists for placeholders.** Sentences like "{spawnLocation}" are filled from word lists. The catalog links each list's code to its file name (`Words/<name>.asset`): use that to match placeholders and lists with certainty instead of guessing.

## I2 Localization: details

Seen on 1 game (IL2CPP build).

- The whole table is one `LanguageSourceAsset` (often named `I2Languages`) inside `resources.assets`. Each term had: term name, type, one string per language, flags, and touch data. Columns can include non language entries (maximum characters, notes, keys, symbols): check their content.
- **Remote updates.** I2 can download translations from Google Sheets at runtime. Check the update frequency setting in the asset: if it is not "Never", the game may overwrite the translation.
- **The name in the language menu** came from ordinary terms ("Polish", "English") translated in each column. Translating the "Polish" term in the Polish column with "Italiano" was enough. Renaming the language and its code in the language list broke the menu (empty entry, game stuck in English): do not start there.
- Because `resources.assets` also holds textures and models, the package for players is the translated text plus the injector, never the file. For the developers, I2 imports a CSV with one column per language.

## Fonts (TextMeshPro)

Seen on 2 games. On the first the SDF fonts had no ì, Ì, Ò, Ù because no shipped language uses them. Detect it with `charcheck.py` during reconnaissance. A fix that worked: build each missing glyph from its acute accent twin (í to ì) by mirroring only the accent, copy metrics and advance from the twin, and place it in a free area of the atlas or in the slot of a character no game language needs. Generate a preview image and have the person check it in game. On the second game `charcheck.py` flagged ì and ò as well, but ò turned out to be in the font: the script is an alert, the pilot is the proof.

## After modifying files

- On macOS the app signature is broken by modified files. The tested game still launched; if one refuses, say so to the person, do not try to bypass system protections.
- Every game update from the store overwrites modified files: reinstall the translation and run `backup.py verify` first.
- Linux builds (and Steam Deck) have their own bundles and catalog, with different CRCs: run the injector on those files separately.
