# 7. Distribution

Never publish, upload or send anything without the user's explicit go.

## Path A: as a mod

Where the game or store supports mods (Steam Workshop, Nexus Mods, mod.io, a mods folder or a loader).

- Follow the platform's rules for content and for AI disclosure. Some platforms require it. Nexus Mods, for example, requires authors to label AI use and lets players filter it. Check the current rules of the platform before uploading, they change.
- Before proposing how to upload, look in the person's earlier projects for publishing files (for example SteamCMD `.vdf` files, a `workshop/` or `publishing/` folder) and reuse them: account, visibility and page style are often already decided there.
- Before uploading, check in the game's code or documentation what it expects inside a mod item. On one game a Workshop item without a `meta.json` holding the mod name was silently ignored.
- Start with restricted visibility if the platform allows it (for example "friends only" on Steam Workshop) until a few people have played it.
- Write the page with `templates/MOD_PAGE.md`, usually in the target language and in English: one description per language when the platform supports it, otherwise both in one page. Always include the AI paragraph.
- Use a clear preview image if the platform needs one.
- If the mod replaces game files or hooks code instead of adding a language through the game's own system, an update can break it the way it breaks a patch. Say it on the page, with the same recovery steps as Path B.
- Say on the page and in the instructions when the game picks up an update. Some games read a compiled copy of the mods, rebuilt only at a given moment (on one game, when the Mods menu is closed): without that step the player keeps the old version.
- When the game ignores the platform on one system, prefer instructions that use the files the official platform already downloaded (for example a one line command that copies them from the store's download folder into the game's mods folder) to external links or files exchanged in comments. The mod's origin stays clear.
- Try every install instruction on a real system before putting it on the page. On Steam, when a Workshop item does not arrive, look first at `steamapps/workshop/appworkshop_<appid>.acf`: the item may wait for the game to be launched once with Steam online.

## Path B: a patch for your own copy

When the game has no mod support.

- Build an installer script that backs up the original files, writes the translated ones, and can restore the originals. `scripts/backup.py` provides the backup, verify and restore logic to build on.
- The package contains only translated text and the installer, never the game's own files. If the game stores text inside a bigger binary file, the installer must patch the player's own copy rather than ship a modified copy of the file.
- It is normal for the first working build to contain modified game files: that is the quickest way to test. Such a build is for personal use only. When the text lives inside a file that also holds textures, models or code (a big `.assets` or archive file), the certified package must be "text plus tools": the translated text and an injector that writes into the player's copy, never the file itself. Verify that the package's injector produces exactly the file that was tested in game (compare them byte for byte).
- Include a README in the user's language and in English: what it is, which game version it was made for, how to install, how to restore, the AI paragraph, the responsibility note.
- Say in the README what an update can do: remove the translation, remove part of it, or leave a mix that looks wrong or does not start. Give the sequence: verify the game files through the store, then install the translation again (see "Game updates" in `06-versioning-and-fixes.md`). It is normal, and saying it from the start is part of the transparency.

Sharing such a patch with friends who own the game is common practice among fans. The responsibility for respecting the game's license and the developers' rights stays with whoever distributes it.

## Path C: proposing it to the developers

Only when it makes sense.

- **Ask the person about past contact with the same studio or publisher.** A previous translation they accepted, ignored or refused changes how to write.
- **Check the developers' stance on AI first.** Look at their FAQ, store page and public statements. If they publicly reject AI generated content, do not propose it to them. The mod path stays open, with clear disclosure.
- If they seem open, write a short, honest message with `templates/DEV_EMAIL.md`: what you did, how, that AI was involved and how a person guided and checked it, that it is a first version open to their corrections, and that you expect nothing in return.
- Do not send the player package. Prepare one for developers in the format their localization system imports (for example a spreadsheet or CSV with a column for the new language and their own keys), without the workarounds of the borrowed slot (the string that said "Italiano" in the Polish slot goes back to the plain translation of "Polish"). Add short notes on tags, placeholders, fonts and sentence fragments.
- Attach it with the glossary. The glossary shows the choices were made, not generated.
- **Attach the files directly**, or share them as a Google Sheet or a Gist. Studios often refuse links to file hosting services (WeTransfer, Filemail and similar) for security reasons. If the contact form does not accept attachments, say in the message that the files are ready and ask where to send them.
- **Decide the rights before writing.** A studio that wants to integrate a translation will ask for written permission to use, modify and distribute it commercially, with no obligations. Ask the person, as an interactive question, what they are willing to grant (usually everything, free) and whether they want to ask for a credit line (for example "Italian translation: <name>"), always as a request, never as a condition. Put the answer in the message from the start, so the studio does not need a second round. This is not legal advice: if the person has doubts, they should ask someone qualified.
- If they say no, accept it. If they ask you to take a mod down, take it down.

## The AI paragraph

Always present, in every page and every README. Plain, not defensive, not apologetic. It says that the translation was produced with an AI under human direction, that the key choices (glossary, tone, names) were made by a person, that it was played and corrected in game, and where to report mistakes. A template is in `templates/MOD_PAGE.md`.

## Labels

Where a platform asks you to choose between labels such as "AI generated" and "AI assisted", explain the definitions to the user and let them choose. A translation where the AI wrote the text and the person directed, chose and corrected it can be argued either way. The honest choice is the one the user can defend if asked.
