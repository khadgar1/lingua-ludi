# 4. Parallel batches

## Formats

Source batches (`batches/batch_NNN.jsonl`) contain lines like:

```json
{"id": "dialog.json:intro.03", "source": "You bought {item} for {price} coins.", "context": "shop"}
```

Translated batches (`translated/batch_NNN.jsonl`) contain the same ids:

```json
{"id": "dialog.json:intro.03", "target": "Hai comprato {item} per {price} monete."}
```

Optional fields in source batches: `context` (screen, speaker, button or narration) and `placeholder_source` (see `01-reconnaissance.md`, text that lives in the code). Translators only see `source` and `context`.

One line per string, same ids, nothing added, nothing dropped. JSON escaping handles quotes and line breaks safely, which is why the format is JSONL and not TSV.

## Segmenting

```
python3 scripts/segment.py --input extract/strings.jsonl --out batches --words 5000
```

About 5,000 words per batch worked well for linear text. Use smaller batches (2,000 to 3,000) for fragile, fragmented text. `segment.py` keeps strings of the same file together when possible, so translators see neighbouring context. Different sections can list the same names (the TV shows in the editor and in the game screens): keep them in the same batch when you can, otherwise check the identical sources across sections after the round.

## The translator brief

Every sub-agent gets the same written brief, built from `templates/TRANSLATOR_BRIEF.md`:

- the game, genre, tone and register decided by the person;
- the full `GLOSSARY.md`, including approved examples;
- the current `LEXICON.tsv`;
- the pilot translations as a reference for tone, regenerated after every glossary decision and before launching the round, so translators never imitate superseded choices;
- the format rules above and the placeholder rules;
- the instruction to run `check.py` on its own output before finishing, and to fix every error;
- the instruction not to invent content, not to skip strings, and to flag doubts in a separate list rather than guessing silently.

Use the strongest model available for translation sub-agents. Quality differences show up in tone and consistency, which are exactly what players notice.

## Rounds

1. Launch 5 or 6 sub-agents in parallel, one batch each. Without parallel sub-agents, translate one batch at a time.
2. When a round ends, run `merge.py` to collect results and find missing or conflicting entries.
3. Run `lexicon.py` to find short strings translated in different ways across batches. It only sees short strings: for key terms that live inside long sentences, use `concordance.py`, which shows every rendering of a term in context:

   ```
   python3 scripts/concordance.py "Assembler" --source extract/strings.jsonl --target build/merged.jsonl --renderings "impaginatore|assemblatore"
   ```
4. **Harmonize by hand**: for each divergence, pick one rendering (ask the person when it is a real choice), fix the batches, update `GLOSSARY.md` and regenerate `LEXICON.tsv`.
5. Collect the doubts flagged by translators and ask the person about the ones that matter. Terms outside the glossary that the doubts mention are often rendered differently by different batches: run `concordance.py` on each of them.
6. Update `STATE.md`: batches done, words done, usage measured, decisions taken.
7. Next round starts with the updated glossary and lexicon.

Measure usage before and after the first round and update the cost estimate for the remaining work. Tell the user if it differs from the initial one.

## Final harmonization

When all batches are in, run one dedicated pass before calling the translation complete. Give a sub-agent (or do it yourself) a written list of rules decided with the person, and check across the whole text:

- formal or informal address for each character, consistently;
- names of recurring objects, places, tags and mechanics across different tables (shop, building, tutorial). Run `titles.py`: it finds names of abilities and items rendered one way in their title and another way inside descriptions;
- tense and style choices made after the pilot.

Record what changed in `CHANGELOG.md`.

## Long runs

For long or overnight runs, keep the computer awake: `caffeinate -i` on macOS, `systemd-inhibit` on Linux, PowerToys Awake or the power settings on Windows.
