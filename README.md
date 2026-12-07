# Lingua Ludi

*The language of the game.*

A free skill for AI agents that helps you translate a video game into a language it will never officially get. The AI does the volume. You make the choices.

I'm Italian, and many of the games I love have no Italian, or only a partial one, and most of them never will. I made this for the others like me: players who would love a game in their own language and know it is probably never going to arrive.

## What it does

It walks you and your agent through a method that has already been used on several complete game translations:

1. **Reconnaissance.** Where the game keeps its text, in which format, how much there is and how fragile it is. Many linear sentences are a lot of work but predictable; a few sentences broken into fragments the engine glues together are less work and much more checking. You get an honest cost estimate before anything starts. Notes for specific engines (for now Unity, LÖVE and Electron) collect problems already met and solved on real games.
2. **When not to translate.** Anti-cheat, licenses that forbid it, an official translation on its way, text mostly inside images. Better to know before spending hours.
3. **Glossary and pilot.** You decide the key terms, the tone, what stays in the original. A small slice is translated and you play it before anything scales.
4. **Parallel batches.** The text is split into batches translated by several sub-agents at once, all with the same brief, glossary and lexicon. After every round, divergent renderings are harmonized.
5. **Checks and rebuild.** Scripts catch broken variables, tags, line breaks and spaces before they reach the game. Then you play.
6. **Versions and fixes.** One certified package at a time. Send a screenshot of a mistake, find the string behind it, fix it, bump the version.
7. **Distribution.** As a mod, with an honest page in two languages and a clear note on AI use. Or, for games without mod support, as a patch for your own copy, with backup and restore.

The skill stops and waits for you at every decision that gives the translation its voice.

## What it does not do

- It does not translate "any game in one click". Every engine stores text in its own way, and extraction has to be understood game by game. The method is reusable; the extractor for your game is written with you.
- It does not distribute game files. Only translated text and the tools to apply it to a copy you already own.
- It does not choose the glossary or the tone. Those stay with you.

## Cost, honestly

Translating a whole game uses a lot of AI usage, and how much depends less on the number of words than on the shape of the text. Many long, linear sentences are the lightest case. A few words broken into fragments, with variables and tight space on screen, can weigh more, because every piece needs checking.

It was built and tested on a Claude Max plan. The measures taken so far are not clean, because other work was always running at the same time, so take them as an order of magnitude: a round of about 30,000 words used roughly a dozen points of session usage and one or two points of weekly usage, with sub-agents. The skill measures the game before starting and again after the first round, and tells you.

On a Pro plan it can work, but it is a risk with big or fragmented games: you are likely to hit usage limits often and spread the work over many sessions. Start with the pilot and measure before committing to the whole game.

## When the game updates

Games change, and a fan translation has to follow them. What happens depends on how the translation was applied.

- **A mod that adds a language through the game's own system.** After an update, at worst some new text shows in the original language. Run the skill again on the new version and update the mod.
- **A patch, or a mod that replaces game files or touches code.** An update can remove the translation, remove only part of it, or leave a mix of translated old files and new original ones. In the worst case the game does not start until the patch is removed. If something looks wrong, first verify the game files through the store (on Steam: Properties, Installed files, Verify integrity), so everything goes back to the original. Then apply the translation again. If the update added text, the skill extracts it again and translates only the difference.

This is the normal life of fan translations, not a defect of this method. Players of heavily modded games know it well: after a patch, the translation is updated too.

## Where it was tested

The method has been used on more than a dozen complete translations, on macOS: Steam games native on Mac, Windows games through CrossOver, and one Windows game sold outside Steam. The games store their text in very different ways (Unity with several localization systems, LÖVE, Electron, plain JSON and XML). The method does not depend on one engine; only the extractor changes.

One studio added the translation to the official game, in a beta update, the day after receiving it.

Each game has a short card in [CASES.md](CASES.md): how the text was made, which path was taken, how it went.

It should work the same way on Windows and Linux, and with other stores, but that has not been verified. If you try it there, a report is welcome.

It was written for and tested with Claude, in the Claude desktop app on Mac. It should work the same way in Claude Code. It follows the open Agent Skills format, so other agents that support it should be able to use it, but this has not been tested.

## Install

**Claude app**: zip the `skills/lingua-ludi` folder and add it as a custom skill from the skills section of the settings. Use the desktop app and connect the folder where you keep your translation project, so Claude can read and write the files. This is the setup the skill was tested with, parallel sub-agents included.

**Claude Code**: copy the `skills/lingua-ludi` folder into `~/.claude/skills/` (for all your projects) or into `.claude/skills/` inside a project.

**Other agents**: put the `skills/lingua-ludi` folder where your agent reads skills. Check its documentation.

Then just ask your agent to help you translate a game.

## Responsibility

Please read this.

- This skill provides a method and scripts. It contains no game content and distributes none.
- You are responsible for what you translate and share: respecting the game's license, the rules of the platform where you publish, and the rights of the developers.
- Do not use it on games with anti-cheat, or on online games whose servers check your files: modified files can get your account banned.
- Always back up before touching game files. The scripts help, but there is no guarantee that a game will not break.
- Declare the use of AI where you publish. Some platforms require it.
- If developers ask you to remove a translation, remove it.

The software is provided as is, without warranty of any kind, as stated in the license.

## For professional translators

Part of this may be useful even if you translate everything by hand: the checks for placeholders, tags and line breaks, the lexicon that finds inconsistent renderings, the tool that takes a tester's screenshot back to its string. See `skills/lingua-ludi/references/08-for-translators.md`. It is written with respect for your work. Many games will never pay for a translation into a smaller language, and this skill was made for those games.

## About the scripts

Python 3, standard library only. No network access, no downloads. Every script is commented, prints what it is about to do, and works on copies. Read them before running them; they are short.

## License

MIT. See `LICENSE`.

## Author

Made by Luca Infante as a personal project.

If you are curious about what I do for work, it's at [Mercurio Solutions](https://mercurio.solutions).
