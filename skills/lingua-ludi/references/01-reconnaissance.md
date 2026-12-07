# 1. Reconnaissance

Goal: know what you are dealing with before translating a single line. Everything found here goes into `STATE.md`.

## First questions for the person

Ask these before touching files, as interactive questions:

- **On which machines will the translation be played?** Mac, Windows, Linux, Steam Deck. Builds for different systems often have their own data files (a Linux build for the Deck has its own bundles), so this decides what to extract and what to package.
- **Where to create the project folder**, unless earlier translation projects of the same person already show where.
- **Any past contact with the same studio or publisher?** A previous translation sent to them, a reply, a refusal. It matters later for distribution.

## If the game is not chosen yet

Look first in the person's earlier projects for reconnaissance already done (lists of games, engines, file listings): it gives the exact title, the app id and the engine for free. If the person has many games and asks which ones to translate, a scan of their library helps: list the installed games and guess the engine from the files in each folder. Treat the guess as a lead. Big studios' own engines can look like a known one, so confirm the engine by opening the game's files before planning anything.

## If you cannot read the install folder

Some systems protect the folder where games are installed (on macOS, Steam games live under `~/Library`, which an agent often cannot open). Do not stop: offer the person two ways to put a copy of the game inside the project folder, for example in `_game_copy/`.

1. **A ready command**, for those who want it quick. Find out the operating system first, then give the command for it:
   - macOS: `rsync -a "$HOME/Library/Application Support/Steam/steamapps/common/<Game>/" "<project>/_game_copy/"`
   - Windows (PowerShell): `robocopy "C:\Program Files (x86)\Steam\steamapps\common\<Game>" "<project>\_game_copy" /E`
   - Linux: `rsync -a "$HOME/.local/share/Steam/steamapps/common/<Game>/" "<project>/_game_copy/"` (on some systems `~/.steam/steam/steamapps/common/`)

   Steam libraries can also live on other drives: they are listed in `steamapps/libraryfolders.vdf`.
2. **By hand**: in Steam, right click the game, Manage, Browse local files, and copy everything into the project folder.

Other stores (GOG, itch.io, Epic) have similar "show installed files" options. After reconnaissance, keep in `original/` only the files that contain text and suggest deleting the full copy.

## Facts about the game

Find the store page with a web search or with the app id read from the game's own files (for Steam, `steam_appid.txt` or the app manifest). Never build a store URL from memory: it can point to another game. Check that developer and publisher on the page match the names in the game's files. Read the AI disclosure on the page now (on Steam, the "AI Generated Content Disclosure" section): a studio that already uses AI for its translations changes the best distribution path from the start.

## Where the text lives

Look in the install folder and list candidate files by extension and size. Where to look first:

- **macOS**: inside the app bundle, `<Game>.app/Contents/Resources/` (for Unity games `.../Contents/Resources/Data/`).
- **Windows and Linux**: next to the executable, often in a `<Game>_Data` folder (Unity) or a `data`, `content` or `assets` folder.

Common patterns:

- **Plain data files.** JSON, XML, CSV, YAML, INI, TXT, Lua or similar tables. Often in a `data`, `localization`, `lang`, `text` or `StreamingAssets` folder. The easiest case.
- **Unity.** Text in `StreamingAssets` (CSV, JSON), in localization plugins (for example tables inside asset bundles), or inside `.assets` / bundle files. Addressables catalogs may store checksums of bundles: a modified bundle can be rejected until the catalog is updated. Check this early.
- **LÖVE (Lua).** A `.love` file (a zip archive) inside the app, or glued to the end of the executable. Text in Lua tables. See `engines/love.md`.
- **Godot.** `.csv` translation tables, `.po` / `.pot` files, or compiled `.translation` resources inside the `.pck`.
- **Unreal.** `.locres` files inside `.pak` archives, often with official or community tools to unpack and repack.
- **GameMaker, RPG Maker, Ren'Py and visual novel engines.** Often have known community tools or built-in translation support (Ren'Py has a `tl` folder system). Look for them before writing your own.
- **Browser or Electron based games.** Text in JavaScript or JSON. Sometimes the engine builds sentences at runtime from fragments. See `engines/electron.md`.
- **Custom binary formats.** Possible, but the cost of writing a reliable extractor can exceed the value. Say so.

Check what each column or field really contains, not only its name: a column called `html-eng` can hold Russian text, and tables often carry non language columns (maximum length, notes, keys). Separate the text in the localization tables from the text in the game's data (names of regions, scenario fields): if the data has a single field in one language for every language the game ships, the game does not localize it. Tell the person what the other languages do before proposing to translate it, and mention the risk of saved games that mix languages. Check also whether the game can download its texts at runtime (some localization plugins update from an online spreadsheet): that would overwrite the translation.

Also check whether the game already ships a language selector, a `languages` folder or a mod loader. An official way to add a language is always better than patching. When the game supports languages from mods, follow in the code every file a language must provide (not only the texts: date formats, fonts, flags, metadata) and how the game loads each one. On one game the file for dates was read in a way that crashed the game with any mod language: found by reading the code, solved with a hook inside the mod.

## Text that lives in the code

Many games show the key itself when a translation is missing. Then some visible text is in no table at all, and it stays in English in every language. Two checks:

- **Compare the keys across the shipped languages.** Keys present only in another language are often text that the original language shows through the key (on one game, 86 names of enemies and items).
- **Search the code for what is passed to the translation function**: literal keys, and fields such as `name`, `title`, `label` that end up there (on the same game, 53 more keys, seen in game as "player attacks").

Add these strings to the extraction with the key as `source`. If another language defines the same string with placeholders, put that language's text in `placeholder_source`, so `check.py` compares the placeholders with it and not with the bare key.

## When the game has a closed list of languages

Many games only load the languages they were built with. Count the places in the code that list the languages (loader, number and date formats, labels, flags, fonts): that count decides between taking a slot and adding a new language. On one game the list appeared in about 8 places, and taking a slot needed only the dictionary plus a few exact patches. Then the simplest path is to take the slot of an existing language. Tell the person, and let them choose, as an interactive question:

- which language is sacrificed (one they will never need, ideally one whose alphabet is close to the target language);
- what the language menu will show. Try the lightest way first: many games print the language names through ordinary translatable strings ("Polish"), and translating that string in the borrowed slot with the target language's name ("Italiano") is enough. Change language codes or the language list only if no such string exists, and prepare the version without the change as a fallback before testing: on one tested game renaming the language in the table broke the menu;
- the language's flag or icon, and its name in every other language: some games show the list of languages in the current language, so the name must change in all of them;
- that dates, numbers, day and month names may come out in the old language, because the game formats them with that language's rules. Put a screen with a date in the pilot to catch it.

## Characters and fonts

Games only ship the letters their languages need. Italian ì, Ò, Ù, for example, may be missing if no shipped language uses them, and the game then shows blanks or squares. Check it early, not in game:

```
python3 scripts/charcheck.py --target translated/pilot.jsonl --reference extract/other_languages.jsonl
```

Extract the texts of all the languages the game ships into a reference file. Characters used by the translation that appear in none of them are the ones to worry about. It is a heuristic: confirm on the font files when the engine allows it, and in the pilot.

If the game uses bitmap fonts and a shipped language brings its own special letters as images (an atlas per font and size), use the same mechanism: draw the missing letters starting from the game's own letters, and let the person judge them in the pilot.

## What the extractor must produce

Write a small extractor in `tools/` that produces `extract/strings.jsonl`, one JSON object per line:

```json
{"id": "file.json:menu.start", "source": "Start game", "context": "main menu button", "file": "file.json"}
```

`id` must be stable and unique, and must let the injector put the translation back in the right place. `context` is optional but valuable: screen, speaker, whether it is a button, a tooltip or narration. When the keys are meaningful (`tutorial.instructions.albumDetails`), the key itself is a context that costs nothing. Write the matching injector at the same time, and test the round trip on untranslated text: extract, inject the source unchanged, launch the game. If the game breaks on an unchanged round trip, the injector is wrong.

## The complexity profile

Word count alone is misleading. Measure two things and report both.

**Volume.** Number of strings, number of words, average words per string.

**Fragility.** Look for:

- placeholders and variables inside sentences (`{0}`, `%s`, `$NAME$`);
- markup and tags (`<b>`, `[color=red]`, rich text);
- sentences composed at runtime from several strings (the engine glues "You bought" + item + "for" + price);
- plurals and genders handled by code rather than by separate strings;
- tight UI space (buttons, labels, tables);
- the same word used as different parts of speech in different places.

Then describe the game in plain words. For example:

- "Many strings, almost all linear sentences": a lot of work, but predictable. Batches can be large.
- "Few strings, but broken into fragments the engine assembles": less volume, much more checking. Batches should be smaller, and every fix must be verified on sentences as they appear on screen, not on the dictionary.

## Distribution path

Decide early, because it changes how you package:

- **Mod**: the game or the store supports mods (Steam Workshop, Nexus Mods, mod.io, a mods folder, a mod loader). Check that the platform works on every system where the game will be played: a game can turn off its store integration on one system (on one game the Workshop worked on Windows, Linux and Steam Deck, but the game ignored it on macOS). Find also, in the code, when the game reloads mods and what it expects inside a mod item. Both end up in the install instructions (see `07-distribution.md`).
- **Patch for your own copy**: no mod support. You build an installer that modifies the player's own copy, with backup and restore.
- **Package for the developers**: the developers might integrate it. See `07-distribution.md` before proposing this.

## Cost estimate

Give an order of magnitude, never a promise. A real measure from the author's setup (Claude Max plan, Opus sub-agents): about 30,000 words per round cost about 12 points of session usage and 1 to 2 points of weekly usage. Sub-agents cost much less than the same work done in one long chat. The first block done in chat was proportionally more expensive.

On smaller plans (for example Claude Pro) the method still works, but big or fragmented games are a real risk: usage limits will be hit often and the work will spread over many sessions. Say this clearly, and suggest measuring on the pilot before committing.

Scale the estimate on the measured word count, then add a margin for fragility: fragmented text means more checking rounds. Tell the user to read their usage bars before and after the first round, and recompute the estimate from that real number. Do it even if the user has already said to go on (see the rules in `SKILL.md`).

## Stop

Present to the user: where the text is, the format, volume, fragility in plain words, the language slot to use, missing characters, distribution path, cost estimate, any red flag. Wait for an explicit go.
