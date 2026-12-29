# Chelovekojaizer

An agent skill and an offline checker that find and fix AI-sounding writing in **Russian, English and Turkish**. The name comes from the Russian *человек*, "a person".

Your AI assistant reads the rules and does the rewriting. A small Python script does what models are bad at: counting patterns and checking that no number, name, link or quote changed along the way.

## Install

For Claude Code, Codex, Cursor, Gemini CLI, Copilot and other agents that read `SKILL.md`:

```
npx skills add pilotarbuza/chelovekojaizer
```

Or copy `skills/chelovekojaizer` into your agent's skills folder, for example `~/.claude/skills/`.

For apps that accept a skill upload, zip the `skills/chelovekojaizer` folder and upload the archive.

If your assistant has no skills at all, paste `SKILL.md` and the file for your language from `references/` into the chat. You lose the automatic check; the rules still work.

## Use

Ask in your own words:

> Humanize this draft, keep all the numbers.

> Очеловечь текст, это пост для канала.

> Bu metni daha doğal hale getir.

Give it a page of your own writing if you can. Your habits outrank the rules.

## The checker

Python 3.9 or newer, nothing to install. Texts never leave your computer.

```
cd skills/chelovekojaizer

python3 scripts/check.py check draft.md
python3 scripts/check.py compare before.md after.md
python3 scripts/check.py calibrate my_texts/ --lang ru -o baseline.json
python3 scripts/check.py check draft.md --baseline baseline.json
```

- `check` lists patterns with line numbers, and measures sentence length, punctuation, nominalizations and more.
- `compare` reports numbers, links, quotes, names and terms that were lost or added. It exits with 1 if there are any.
- `calibrate` learns the normal range from at least 20 texts written by people, ideally in your genre. Without a baseline the metrics have no "good" or "bad" values, because research has not established any.

Add `--json` for machine-readable output.

## What is inside

| Path | Contents |
|---|---|
| `SKILL.md` | The editing procedure and the hard rules |
| `references/catalogue.md` | Catalogue of AI writing errors, from invented sources to emoji bullets |
| `references/ru.md`, `en.md`, `tr.md` | Rules, fixes and exceptions for each language |
| `references/genres.md` | Structure of essays, papers, news, posts, letters, fiction, docs |
| `references/sources.md` | Studies behind the rules, and what is still unknown |
| `data/*.json` | Patterns used by the script; easy to extend |

## Limits

- It cannot tell who wrote a text. People use every one of these patterns. Please do not use it to accuse anyone.
- It is not built to beat AI detectors and makes no promise about them.
- Evidence is uneven. English is well studied, Russian partly, Turkish barely. Each rule carries a grade from A (measured) to D (our opinion).
- `compare` works on the surface. It misses changed meaning and numbers written as words.
- Word lists go out of date with every model release.

## Contributing

Corrections from native speakers of Turkish are especially welcome. To add a pattern, edit the file in `data/`, include an evidence grade, and add a test with a sentence it must catch and one it must leave alone.

```
python3 -m unittest discover -s tests
```

## License

MIT
