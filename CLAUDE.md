# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This repo turns the notes, teachers' material and old exams of a CS degree at USAL into sourced Anki decks, in Spanish. Read `docs/anki-mining-plan.md` for the card and sourcing rules before writing cards. `anki/README.md` tracks which subject is next.

## Commands

```sh
uv run anki/build.py   # checks every citation, then writes anki/usal.apkg
```

There is no test suite: the build is the check. It exits 1, listing each bad card, and writes no package if any card fails.

## How it fits together

- `UNI/` is the source corpus: 4.7 GB, gitignored, read-only. Many folders are near-duplicates (`Primero`/`1Primero`), but each can hold files the other lacks.
- `anki/notas/<asignatura>.toml` is the source of truth, one file per subject. `mazo` sets the deck (under `USAL::`) and each `[[nota]]` is one card. `[fuentes]` defines short aliases for the source paths.
- `anki/build.py` looks for each card's `cita` on page `pag` of `fuente`, a path relative to `UNI/`. Only letters and digits are compared. Files that aren't PDFs are converted with LibreOffice into `anki/.cache/`.

## Things that break silently

- A card's `id` is its Anki guid. Renaming one loses that card's review history. So does changing the model id or fields in `build.py`.
- `pdftotext` mangles formulas (f′ becomes f). Read maths pages as images, and quote the prose around a formula. Use `visual = true` only when a page has no usable text, since it skips the quote check.
- Use TOML literal strings (`'''`) for `p` and `r`, so LaTeX needs no escaping. A third derivative `f'''` ends the string: write `f^{(3)}`. Write `\lt`, not `<`, inside formulas.

## Workflow

- Commit as you go, at least once per subject.
- Mine one subject at a time, without subagents.
