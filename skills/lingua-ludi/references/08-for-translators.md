# 8. A note for professional translators

This skill was made by a player, for players. But part of it may be useful to people who translate for a living, and it is written with respect for that work.

## What may help you even if you translate everything by hand

- the extraction and reinjection discipline, with stable ids and round trip tests;
- `check.py`, which catches broken placeholders, tags, line breaks and edge spaces before they reach a build;
- `lexicon.py`, which finds the same short string translated in two ways across a large project;
- `find.py`, which takes a piece of text from a tester's screenshot back to its id;
- the versioning and single package rules.

None of these replace your judgment. They check your work, they do not do it.

## If you use the AI part

- Check your contracts and your clients' rules first. Many localization contracts forbid AI or require disclosure.
- Treat the AI output as a draft to review line by line, with the glossary and the tone under your control.

## On the economics

For many games, a professional translation into a given language is never going to happen: the developers judge that the market is too small to pay for it. In those cases fan translations do not take work from anyone; they fill a gap that would otherwise stay empty. That is the space this skill was made for. For games that would hire professionals, the situation is different, and this skill does not pretend otherwise.
