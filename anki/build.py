# /// script
# requires-python = ">=3.11"
# dependencies = ["genanki"]
# ///
"""Check every citation in notas/*.toml, then write usal.apkg. Run: uv run anki/build.py"""
import hashlib, html, re, subprocess, sys, tomllib, unicodedata
from functools import lru_cache
from pathlib import Path

import genanki

HERE = Path(__file__).resolve().parent
UNI = HERE.parent / "UNI"
BAD_LT = re.compile(r"<(?!/?(?:b|i|br|ul|ol|li|code|pre|img|table|tr|td|th|sub|sup)\b)")


def norm(s):
    """Letters and digits only, so accents, ligatures and line breaks don't matter."""
    s = unicodedata.normalize("NFKD", s.replace("ı", "i"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


@lru_cache(None)
def pages(src):
    """Text of each page. Anything that isn't a PDF goes through LibreOffice first.
    Lecture transcripts (.txt) are split by form feeds: page N holds minute N-1."""
    path = UNI / src
    if path.suffix == ".txt":
        return [norm(p) for p in path.read_text().split("\f")[:-1]]
    if path.suffix.lower() != ".pdf":
        out = HERE / ".cache" / hashlib.md5(path.read_bytes()).hexdigest()
        if not list(out.glob("*.pdf")):
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out, path],
                           check=True, capture_output=True)
        path = next(out.glob("*.pdf"))
    text = subprocess.run(["pdftotext", path, "-"], check=True, capture_output=True).stdout
    return [norm(p) for p in text.decode("utf8", "replace").split("\f")[:-1]]


def problems(n):
    for k in ("id", "tema", "p", "r", "fuente", "pag", "cita"):
        if not n.get(k):
            yield f"missing '{k}'"
            return
    if BAD_LT.search(n["p"] + n["r"]):
        yield "raw '<' would be read as HTML: use \\lt"
    exam = n.get("examen", "").split(" | ")[0]
    if exam and not (UNI / exam).is_file():
        yield f"exam not found: {exam}"
    if not (UNI / n["fuente"]).is_file():
        yield f"source not found: {n['fuente']}"
        return
    pp = pages(n["fuente"])
    if not 1 <= n["pag"] <= len(pp):
        yield f"page {n['pag']} out of range (1-{len(pp)})"
    elif not n.get("visual"):
        if len(norm(n["cita"])) < 12:
            yield "quote too short to check"
        elif norm(n["cita"]) not in pp[n["pag"] - 1]:
            yield f"quote not on page {n['pag']}: {n['cita']}"


# Never change this id or the field list: Anki would treat every card as new.
MODEL = genanki.Model(
    1735064219, "USAL",
    fields=[{"name": f} for f in ("Pregunta", "Respuesta", "Fuente", "Ampliar")],
    templates=[{
        "name": "Tarjeta",
        "qfmt": "{{Pregunta}}",
        "afmt": "{{FrontSide}}<hr id=answer>{{Respuesta}}"
                "<div class=src>{{Fuente}}{{#Ampliar}}<br>Ampliar: {{Ampliar}}{{/Ampliar}}</div>",
    }],
    css=".card{font:20px/1.5 sans-serif;text-align:center;max-width:40em;margin:auto}"
        ".src{font-size:13px;opacity:.65;margin-top:2em;text-align:left}",
)


def source_html(n):
    where = f"min. {n['pag'] - 1}" if n["fuente"].endswith(".txt") else f"p. {n['pag']}"
    out = f"{html.escape(n['fuente'])}, {where}<br>«{html.escape(n['cita'])}»"
    if n.get("examen"):
        out += f"<br>Preguntado en: {html.escape(n['examen'])}"
    return out


def main():
    errors, seen, decks = [], set(), []
    for f in sorted((HERE / "notas").glob("*.toml")):
        data = tomllib.loads(f.read_text())
        name = "USAL::" + data["mazo"]
        deck = genanki.Deck(int(hashlib.md5(name.encode()).hexdigest()[:7], 16), name)
        alias = data.get("fuentes", {})
        for n in data["nota"]:
            for k in ("fuente", "examen"):  # "T1 | Problema 3" -> "path/Tema1.pdf | Problema 3"
                head, *rest = n.get(k, "").split(" | ")
                n[k] = " | ".join([alias.get(head, head), *rest])
            errs = list(problems(n))
            if n.get("id") in seen:
                errs.append("repeated id")
            seen.add(n.get("id"))
            errors += [f"{f.name} {n.get('id')}: {e}" for e in errs]
            if not errs:
                deck.add_note(genanki.Note(
                    MODEL, [n["p"], n["r"], source_html(n), n.get("ampliar", "")],
                    guid=n["id"], tags=[f"{f.stem}::{n['tema']}", *n.get("tags", [])]))
        decks.append(deck)
        print(f"{len(data['nota']):5}  {name}")
    if errors:
        sys.exit("\n".join(errors))
    pkg = genanki.Package(decks)
    pkg.media_files = [str(p) for p in (HERE / "media").iterdir()]
    pkg.write_to_file(HERE / "usal.apkg")
    print(f"{len(seen):5}  total -> {HERE / 'usal.apkg'}")


main()
