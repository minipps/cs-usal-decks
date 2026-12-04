# CSNotes

About 2,300 Anki flashcards covering a Computer Science degree at the University of Salamanca (USAL). They are in Spanish, with key terms in English too.

The cards focus on theory: maths, algorithms, software engineering, networks, security, hardware, operating systems, databases and more. Each one shows its source on the back, with the file, the page and a short quote.

## What's here

- `anki/notas/`: the cards, one or more text files per subject
- `anki/build.py`: checks every citation and builds the Anki package
- `anki/README.md`: progress by subject, and mistakes found in the source material
- `docs/`: the plan and the rules for writing cards

The class notes, slides and exams behind the cards (`UNI/`) are not in the repo.

## Getting the decks

```sh
uv run anki/build.py
```

Then import `anki/usal.apkg` into Anki. Building needs the `UNI/` folder, [uv](https://docs.astral.sh/uv/), LibreOffice and `pdftotext`.
