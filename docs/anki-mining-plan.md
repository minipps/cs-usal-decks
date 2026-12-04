# Mining Anki notes from the USAL corpus

## Context

You want Anki decks built from your whole degree (`UNI/`): your notes, teachers' material and old exams. Every card should be sourced, theory should get most of the cards, and decks should be split by theme.

**Your choices:** Spanish cards with English terms in brackets, about 2,500 notes, one subject at a time with no subagents, and no lecture recordings for now.

**What the corpus looks like**
- There are 1,437 documents, but only 974 are unique. `Primero`/`1Primero`, `Segundo`/`2Segundo` and `Tercero`/`3Tercero` largely overlap, though each has some files the other lacks.
- The PDFs come to about 22,000 pages. About 2,270 of those have little or no text (scans and images).
- Text extraction breaks formulas: f′(x) becomes f(x). Maths pages have to be read as images.
- Your notes and the student-solved exams contain mistakes. For example, `Bloque 1 Espacios Vectoriales.pdf` defines an intersection with "o" instead of "y". They show what matters, but can't be the only authority for an answer.

## Decks (target notes)

| Theme | Subdecks |
|---|---|
| Matemáticas (550) | Álgebra lineal 160 · Cálculo 160 · Estadística 120 · Álgebra computacional 110 |
| Ingeniería del software (350) | IS I+II 200 · Gestión de proyectos 110 · IPO 40 |
| Teoría y algoritmos (300) | Informática teórica 150 · Estructuras de datos y algoritmos 150 |
| Redes y seguridad (250) | Redes I+II 140 · Seguridad 110 |
| Hardware (250) | Arquitectura 120 · Computadores I+II 90 · Periféricos 40 |
| Sistemas (230) | Distribuidos 130 · Operativos 70 · Administración 30 |
| Bases de datos (150) | Diseño + Sistemas de BBDD 150 |
| Física y señales (150) | Señales 80 · Fundamentos físicos 70 |
| Empresa y derecho (100) | Derecho informático 60 · OGE 40 |
| Programación (100) | Prog I+II 35 · Prog III + IGU 30 · Avanzada + iOS (DAA) 25 · Animación 10 |
| Inteligencia artificial (70) | FSI 70 |

Decks are named `USAL::Matemáticas::Cálculo`, and so on. Targets are ceilings: I won't pad a deck to reach one.

**Known gaps**
- **Operativos:** I found only one set of topic slides (`T2-Procesos.pdf`), plus your summary and student-answered questions. The real source is the recorded lectures. Transcribing just those is the best later addition.
- **FSI:** only Tema 1 has slides. The rest relies on your summary and old exams.
- **Cálculo, Álgebra:** I found no old exams, so problem sheets take their place.

## Files to create

Everything goes in `/home/dawn/Code/CSNotes/anki/`. `UNI/` is never modified.

- `README.md`: a checklist of subjects with their chosen sources, and a list of errors found in the sources. Any new session can resume from here. The card rules stay in this document.
- `notas/<asignatura>.toml`: one file per subject. TOML literal strings need no escaping for LaTeX.
- `build.py`: checks every citation, then writes `usal.apkg`. It is a single `uv` script using `genanki`.
- `media/`: cropped diagrams, only where a card needs one.
- `.cache/`: Word and PowerPoint files converted to PDF with the installed LibreOffice, so they have page numbers.

```toml
[[nota]]
id = "algebra-lineal-012"      # stable, so re-importing updates the card and keeps your progress
tema = "aplicaciones-lineales"
p = '''Si \(T: E \to V\) es lineal y \(\dim E\) es finita, ¿qué relaciona \(\dim E\) con el núcleo (kernel) y la imagen?'''
r = '''\(\dim E = \dim \ker T + \dim \operatorname{Im} T\)'''
fuente = "#APUNTES UNI/1Primero/…/Tema2.pdf"   # supports the answer
pag = 7
cita = '''short verbatim quote from that page'''
examen = ""                    # optional: exam where this was asked
ampliar = ""                   # optional: textbook chapter or URL
```

## Sourcing rules

1. **Every card shows its source on the back:** file, page and a short quote. It also shows the exam that asked it and further reading, when there are any.
2. **Order of authority:** teacher's material or textbook, then exams with official solutions, then your notes, then student-solved exams.
3. **Uncorroborated claims:** a fact found only in the last two is tagged `sin-contrastar`. If sources conflict, the better one wins and the error is logged in `README.md`.
4. **Outdated material:** law, cryptography and similar topics are checked against current sources on the web. The card gives today's answer, links the source and notes what changed.
5. **Automatic check:** `build.py` fails if a file or page doesn't exist, a quote isn't on its page, or an id is repeated. I tried the quote matching on two real pages and it worked.
6. **Formulas and scans:** text matching can't check these, so they are marked `visual = true`. I re-read the page image against the finished card.

## Steps

1. **Set up.** Write `build.py` and `README.md`.
2. **Pilot.** Mine 30 notes from Álgebra lineal, then **stop for your review**. You import them and tell me what to change about style, difficulty or length.
3. **Mine the subjects in this order:** Álgebra lineal, Cálculo, IS, the rest of Matemáticas, Informática teórica, then down the table. Programación goes last. For each subject:
   1. Pick the sources: newest slides, your summary and exams, with duplicates removed. Textbooks are for lookup only. Vendor docs (Eclipse, JADE) and lab code are skipped.
   2. Read the exams or problem sheets first, and give recurring topics more cards.
   3. Read the teacher's material, then your notes. Save cards after each document so nothing is lost if a session ends.
   4. Search the existing cards for overlap. Graphs, for example, appear in both Álgebra computacional and EDA.
   5. Run the build, do the visual re-check, tick the checklist and report the count and any errors found.

To continue in a later session, say "mine the next subject in `anki/README.md`".

**Card style:** one fact per card, question and answer only (no cloze), MathJax for formulas. Cards favour "why", "when" and "what's the difference" over lists. Programming cards cover concepts, not syntax.

## Verification

- `uv run anki/build.py` passes with no citation errors. Before the pilot, I'll break one quote on purpose to confirm the check catches it.
- Import `usal.apkg` twice into a throwaway collection using the installed `anki` library. The note count must match the TOML files, with no duplicates the second time. Your real collection is never touched.
- In the pilot, you check in Anki that formulas, accents and sources display properly.
