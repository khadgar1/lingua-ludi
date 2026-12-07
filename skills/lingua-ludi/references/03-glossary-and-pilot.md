# 3. Glossary and pilot

This is where the translation gets its voice. It belongs to the person.

## The glossary

1. Scan `extract/strings.jsonl` for recurring key terms: game mechanics, resources, places, factions, titles, invented words, interface verbs.
2. For each term, first show two or three real strings of the game where it appears, rendered with each option, including places where the term changes role (a noun that is also a verb). Without real sentences people often cannot choose. If the term is gamer jargon (perk, debuff, nova), explain it in one line first: what it means and what it does in this game. If the person does not know it, many players will not either.
3. For terms of a real field (music business, finance, railways, medicine), check first how professionals in the target language actually say it, with a quick search, and put two lines of that check next to the options. On one game this changed the answer: the dictionary word and the trade word meant two different jobs.
4. Propose two or three renderings with a short reason (closer to the original, more natural, consistent with how the genre is usually translated in that language, what a real professional in that field would say).
5. Ask the person to choose with interactive questions, one per term or small group of terms. Do not pre-select silently and do not list the options in prose.
6. Also ask about the general choices:
   - register and tone (formal or informal address, how characters speak, which characters use the formal form);
   - **the player character's gender**, if the game never states it. In languages with grammatical gender it changes hundreds of sentences: decide whether to use neutral phrasing, one gender, or both. Ask before the pilot;
   - what to keep in the original (proper names, brand names, invented words);
   - narrative tense and style, if the game has prose;
   - punctuation conventions of the original that must be kept (for example dashes in dialogue).
7. For terms that appear on narrow buttons, note in the glossary whether a short form is allowed there ("merchandising", but "MERCH" on the button).
8. Write everything in `GLOSSARY.md`, using the format in `templates/GLOSSARY.md`.

Before translating the pilot, run the glossary pass on the pilot strings themselves: terms that appear only there get asked too. If you prefer to move on, render them provisionally, mark them as provisional in `STATE.md` and ask after the pilot.

Real examples of decisions that matter: a railway game where "Dispatcher" becomes the term actually used in that country's stations rather than the dictionary word; an occult game where an invented school of magic gets a name that sounds invented in the target language too; a detective game where a pun in the title mechanic gets a new pun rather than a literal translation.

If an earlier game in the same series already has an official translation in the target language, use it as a reference for established terms.

## The pilot

The pilot is never skipped. When you propose to leave part of the game for later (an editor, a DLC), say clearly that the choice is about the batches after the pilot.

1. Pick a small, representative slice, starting from what the person actually sees. Tables often keep old and new versions of the same content (`Tutorial_` and `NewTutorial_`): ask for a screenshot of the first screens, find those strings with `find.py` (search in the language of the borrowed slot if there is one), and build the pilot around them. Include the main menu, the first scene or tutorial, a few tooltips, at least one example of every fragile pattern found in reconnaissance. Always include **a screen with a date or a number** (formatting can come from another language's rules) and **a long text box** (line breaks and overflow). If a new game starts with a long tutorial, the pilot can be bigger than usual: half a tutorial in the original language does not let the person judge the tone. Size the pilot in words, not strings: on a small game full of short labels, 350 strings were only a third of the words.
2. Translate it with the glossary.
3. Run `check.py` and `charcheck.py` on it. Read the translators' doubts and settle the ones that can be checked now, in the code or by asking the person, instead of waiting for a screenshot ("the next button" was ambiguous in the doubts, and wrong on screen).
4. Inject, build and install it on a copy (or with backup). From the pilot on, give the person short commands for what they repeat: one command each, no arguments, the backup made automatically the first time. How many depends on the path:
   - a mod (store workshop, mods folder, mod loader): usually no script, at most one that copies the mod in place;
   - a new language slot: install and restore;
   - a borrowed slot: install, a fallback variant (for example without renaming the language) and restore.

   Write them for the person's system (`.sh` on macOS and Linux, `.bat` or `.ps1` on Windows) and give each command in the plain form for the person's shell and system (`tools/install.sh` on macOS and Linux, after setting the execute permission and checking it again after every change to the script). If "permission denied" appears, `bash tools/install.sh` works without the permission. If the person's earlier projects already have such scripts, use the same names.
5. Ask the person to play it and report: wrong terms, tone, truncated text, broken layout, anything that sounds off.

## Stop

Do not scale until the person has played the pilot and confirmed it. Update the glossary with what the pilot taught. Save one approved example (a few source and translation pairs the person liked) in `GLOSSARY.md` under "Approved examples": it will go into every translator brief.
