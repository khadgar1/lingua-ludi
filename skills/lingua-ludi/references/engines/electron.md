# Engine note: Electron

Read this when reconnaissance shows a game built on Electron (a web app packaged as a desktop program). It collects problems already met on real games and how they were solved. Each point says how many games it was seen on: one game is a lead to verify, not a rule.

## Recognizing it

- macOS: `<Game>.app/Contents/Frameworks/Electron Framework.framework` and `Contents/Resources/app.asar`.
- Windows and Linux: a `resources/app.asar` next to the executable, and Chromium files (`.pak`, `chrome_100_percent.pak`, `v8_context_snapshot.bin`).
- `app.asar` is an archive: a JSON header followed by the files. A small reader is enough to list and extract it; write one in `tools/` or use the official `@electron/asar` package if the person agrees to install it.

## Where the text lives (1 game)

Often inside a JavaScript bundle (webpack, Metro, Vite), not in separate files. On one game, an app made with Expo and React Native Web, each language was a dictionary of the `typesafe-i18n` library compiled into JavaScript objects, one module per section, all inside a 21 MB bundle. Look first for JSON files next to the bundle: some games load their languages from outside.

To read the dictionaries, evaluating the modules with `node` is safer than a hand written parser for JavaScript objects. It means running the game's code, so limit it to the modules that contain only data (object literals, no function calls) and check that before evaluating them.

## Integrity checks (1 game)

Electron can protect `app.asar` with fuses, switches compiled into the framework. Look for the fuse string in the framework binary, and for `ElectronAsarIntegrity` in `Info.plist` on macOS.

- With `EnableEmbeddedAsarIntegrityValidation` on, a SHA256 hash of the archive header is stored in `Info.plist` (macOS) or in the executable's resources (Windows). A changed archive with the old hash does not start.
- Every file inside the archive also has its own integrity: a hash of the whole file and a hash per block (usually 4 MB). Recompute both for the replaced file and move the offsets of the files that follow.
- Before writing a new header, check your tool: serialize the original header again and confirm it is identical byte for byte. If it is not, the tool would change more than the file you replace.
- After building, read the hash of the new header and check that `Info.plist` contains exactly that hash.

## Signature on macOS (1 game)

Changing `app.asar` and `Info.plist` breaks the app's Apple signature, and macOS refuses to start it (on Steam: "OS Error 256"). Seen remedy, with the person's consent:

1. diagnose first: `codesign --verify --deep --strict "<Game>.app"` and look for quarantine attributes;
2. remove the quarantine: `xattr -dr com.apple.quarantine "<Game>.app"`;
3. sign again locally, ad hoc, with no certificate and no network: `codesign --force --deep --sign - "<Game>.app"`;
4. verify again.

Put these steps in a script that the install script calls. The restore script puts back the original files but not the original signature: to return to the original state the person also runs the store's file check (on Steam, Properties, Installed files, Verify integrity of game files). Write it in the README.

## Small patches to the code (1 game)

Taking a language slot often needs changes outside the dictionaries: number and date formats, abbreviations, the flag, the language name. Write each patch as an exact text replacement with the expected number of matches, and stop the build if the count differs. After a game update the patch then fails clearly instead of breaking the game.

Look also for English fallbacks next to the dictionary calls, such as `LL?.key() ?? "View more"` or `|| "View more"`: when the call returns nothing, the fixed text appears in every language. Treat them as counted patches too.

Some text is drawn by code that no dictionary reaches (on one game, animated counters wrote "$" and the thousands separator by hand, the same in every language). Check what the other languages show before patching it: if the developers made the same choice for everyone, leaving it is usually the safer call.

## Updates

A store update replaces `app.asar` and `Info.plist`: the patch disappears and the game starts in the original state. Extract again, compare the strings, translate only the new ones, run the counted patches (they tell you what changed), rebuild and sign again.
