# Translator brief · <game> → <language>

You translate one batch of a video game into <language>. A person has made the key choices; your job is to apply them faithfully and well.

## The game
- Genre and setting:
- Tone of the original:
- Register and form of address decided:
- Player character's gender decided:

## Your input and output
- Input: `batches/<batch>.jsonl`, one JSON object per line with `id`, `source` and sometimes `context`.
- Output: `translated/<batch>.jsonl`, one JSON object per line with the same `id` and your `target`. Same ids, same order, nothing added, nothing skipped.

## Rules
1. Follow `GLOSSARY.md` exactly. Follow `LEXICON.tsv` for strings already translated elsewhere.
2. Keep every placeholder, variable and tag exactly as it is: `{0}`, `{name}`, `%s`, `%d`, `$VAR$`, `<b>`, `[color]`. You may move them inside the sentence if the grammar requires it, but never change, drop or add them.
3. Keep the same number of line breaks.
4. Keep leading and trailing spaces exactly: the engine may glue this string to another one.
5. In strings with line breaks, no line may be longer than the longest line of the source: many text boxes do not wrap by themselves. Move the breaks if needed.
6. Keep the style of the original. Do not make it more formal, more poetic or more modern than it is.
7. If a string is a fragment of a sentence assembled by the game, translate it so it still works when glued to its neighbours. If you cannot, flag it.
8. Do not add typographic symbols that the original does not use (°, ª, …, curly quotes): the game's fonts may lack them. Rephrase instead ("quarto", not "4°").
9. If the game uses the slot of another language, the string with that language's name (for example "Polish") is translated with the name of the target language (for example "Italiano"), because that is what players will look for in the menu.
10. Do not invent content. Do not explain. Do not add notes inside `target`.

## Before finishing
Run:
```
python3 scripts/check.py --source batches/<batch>.jsonl --target translated/<batch>.jsonl --glossary GLOSSARY.md
```
Fix every error. Look at every warning.

## Doubts
Write doubts in `translated/<batch>.doubts.md`: id, the problem, your choice. Never guess silently on something that changes meaning.

At the end of the same file add a section `UI QUOTES`: every button or menu label quoted inside a sentence ("press NEXT WEEK"), one per line as `English -> <language>`. It is used to align the tutorial with the real buttons.
