# Engine note: LÖVE

Read this when reconnaissance shows a LÖVE game (Lua). It collects problems already met on real games and how they were solved. Each point says how many games it was seen on: one game is a lead to verify, not a rule.

## Recognizing it

- A `.love` file inside the app (`<Game>.app/Contents/Resources/` on macOS), or a game fused to the executable: the `.love` archive is appended to the end of `love.exe` or of the Linux binary.
- A `.love` file is a plain zip archive. Copy it into the project and unzip the copy. For a fused executable, most zip tools can still open it, because the zip directory sits at the end of the file.
- Inside: `main.lua`, `conf.lua` (the game identity, which names the save folder) and the game's Lua files.

## Where the text lives (1 game)

Text in Lua tables, one file per area, for example `return { fields = { key = "text" } }`. Read them with a small, strict parser: accept only the forms you have seen (double and single quoted keys and strings, the escapes actually used) and stop with an error on anything else. A parser that skips what it does not understand loses strings in silence. Do not run the game's Lua to read the tables: it can have side effects, and a parser is easier to check.

## Languages from mods (1 game)

The game read extra languages from its mod folder: a folder per language with the texts as JSON, a metadata file (code, name shown in the menu), a flag image, and other files the language must provide. Two things learned:

- **Follow every file in the code**, not only the texts. One of them (the date format) was read as text and then called as a function: any mod language crashed the game on the screen that shows a date. A hook inside the mod replaced the date function when the language was active. Found by reading the code, not by playing.
- **Text that lives in the code.** The translation function showed the key when a translation was missing. 86 strings existed only in the other shipped language, 53 were names written in the code and passed to the translation function. See "Text that lives in the code" in `01-reconnaissance.md`.

## Bitmap fonts (1 game)

Pixel fonts with ASCII letters only. The other shipped language brought its special letters (Ä, Ö, Ü) as PNG atlases, one per font and size, plus a file mapping each character to its place in the atlas. The target language's accented letters were drawn the same way, starting from the game's own letters, and the person judged them in game. Capitals with accents need the most care: they have little room above the letter.

## Mods and updates (1 game)

- The game did not read the mod folder directly but a compiled copy, rebuilt only when the Mods menu was closed. After every update the player has to open and close that menu. Write it in the install instructions and on the page.
- The mod folder is in the LÖVE save folder, named after the game identity in `conf.lua` (on macOS under `~/Library/Application Support/`). Installing is a copy into that folder: no backup of game files is needed, because none are touched.
- Workshop integration lived in the game's Lua code. On macOS the code turned Steam off, so Workshop items were downloaded by Steam but never read: a one line command copied them into the mod folder. A Workshop item without a `meta.json` holding the mod name was ignored. Read the integration code before uploading.

## After modifying files

Nothing of the game is modified on this path: the translation is a mod. If a game offers no mod support and the text must go into the `.love` archive, repack a copy of the archive, never ship it, and treat it as Path B in `07-distribution.md`.
