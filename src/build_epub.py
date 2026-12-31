"""Build an annotated intensive-reading EPUB from annotated JSON.

Input schema (see SKILL.md for how an agent produces it):

{
  "title": "Book title",
  "author": "Original author",
  "language": "en",
  "tier": "fluent",                // starter | fluent | advanced
  "chapters": [
    {
      "title": "Chapter 1",
      "paragraphs": [
        {
          "sentences": [
            {
              "chunks": [
                {"text": "It is a truth", "translation": "..."},
                {"text": "universally acknowledged,", "translation": "..."}
              ],
              "notes": [
                {"kind": "pattern", "text": "..."},
                {"kind": "culture", "text": "..."},
                {"kind": "vocab", "word": "acknowledged",
                 "tags": ["CET-6", "IELTS"], "text": "..."}
              ]
            }
          ]
        }
      ]
    }
  ]
}

Rendering: layer 1 is the original with red slash chunk marks; layer 2
(chunk translations) and layer 3 (notes) fold out via <details>. Each
paragraph ends with a clean re-read block: original text, no marks.

Pure standard library. Usage:
    python3 build_epub.py annotated.json -o book.epub
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import zipfile
from pathlib import Path

TIERS = {"starter", "fluent", "advanced"}
NOTE_KINDS = {"pattern", "culture", "context", "vocab", "grammar"}

CSS = """
body { font-family: Georgia, 'Songti SC', serif; line-height: 1.9; margin: 5%; }
h1 { font-size: 1.4em; text-align: center; }
.sentence { margin: 0 0 0.4em 0; }
.slash { color: #c0392b; font-weight: bold; padding: 0 0.15em; }
details { margin: 0 0 0.8em 0; font-size: 0.92em; }
summary { color: #888; cursor: pointer; font-size: 0.85em; }
.translation { color: #444; }
.chunk-tr { margin: 0.15em 0; }
.chunk-tr .en { color: #999; }
.notes { color: #555; border-left: 3px solid #e8dcc8; padding-left: 0.8em; }
.tag { background: #f3e9d2; border-radius: 3px; padding: 0 0.35em;
       font-size: 0.8em; margin-right: 0.3em; }
.reread { background: #faf7f0; border-radius: 6px; padding: 0.7em 1em;
          margin: 1em 0 1.6em 0; }
.reread .label { color: #b08d57; font-size: 0.8em; letter-spacing: 0.1em; }
"""


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def validate(data: dict) -> None:
    if not data.get("title"):
        raise ValueError("missing 'title'")
    tier = data.get("tier", "fluent")
    if tier not in TIERS:
        raise ValueError(f"tier must be one of {sorted(TIERS)}, got {tier!r}")
    chapters = data.get("chapters")
    if not chapters:
        raise ValueError("missing or empty 'chapters'")
    for ci, chapter in enumerate(chapters):
        for pi, para in enumerate(chapter.get("paragraphs", [])):
            for si, sent in enumerate(para.get("sentences", [])):
                where = f"chapter {ci} paragraph {pi} sentence {si}"
                chunks = sent.get("chunks")
                if not chunks:
                    raise ValueError(f"{where}: missing 'chunks'")
                for chunk in chunks:
                    if not chunk.get("text"):
                        raise ValueError(f"{where}: chunk missing 'text'")
                for note in sent.get("notes", []):
                    if note.get("kind") not in NOTE_KINDS:
                        raise ValueError(
                            f"{where}: note kind must be one of "
                            f"{sorted(NOTE_KINDS)}, got {note.get('kind')!r}"
                        )


def sentence_original(sent: dict) -> str:
    return " ".join(c["text"].strip() for c in sent["chunks"])


def render_sentence(sent: dict) -> str:
    chunks = sent["chunks"]
    marked = '<span class="slash">/</span>'.join(
        esc(c["text"].strip()) for c in chunks
    )
    parts = [f'<p class="sentence">{marked}</p>']

    translations = [c for c in chunks if c.get("translation")]
    if translations:
        rows = "".join(
            f'<p class="chunk-tr"><span class="en">{esc(c["text"].strip())}'
            f'</span><br/>{esc(c["translation"])}</p>'
            for c in translations
        )
        parts.append(
            f'<details><summary>逐块翻译</summary>'
            f'<div class="translation">{rows}</div></details>'
        )

    notes = sent.get("notes", [])
    if notes:
        items = []
        for note in notes:
            tags = "".join(
                f'<span class="tag">{esc(t)}</span>' for t in note.get("tags", [])
            )
            word = f"<b>{esc(note['word'])}</b> " if note.get("word") else ""
            items.append(f"<p>{tags}{word}{esc(note.get('text', ''))}</p>")
        parts.append(
            f'<details><summary>语境 · 文化 · 句型</summary>'
            f'<div class="notes">{"".join(items)}</div></details>'
        )
    return "\n".join(parts)


def render_paragraph(para: dict) -> str:
    sentences = para.get("sentences", [])
    body = "\n".join(render_sentence(s) for s in sentences)
    clean = " ".join(sentence_original(s) for s in sentences)
    reread = (
        f'<div class="reread"><div class="label">CLEAN RE-READ · 无标记重读</div>'
        f"<p>{esc(clean)}</p></div>"
    )
    return body + "\n" + reread


def render_chapter(chapter: dict, lang: str) -> str:
    title = esc(chapter.get("title", "Chapter"))
    paras = "\n".join(render_paragraph(p) for p in chapter.get("paragraphs", []))
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="{esc(lang)}">
<head><title>{title}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body><h1>{title}</h1>
{paras}
</body></html>
"""


def build_epub(data: dict, out_path: Path) -> Path:
    validate(data)
    lang = data.get("language", "en")
    title = data["title"]
    author = data.get("author", "Unknown")
    chapters = data["chapters"]

    manifest_items = []
    spine_items = []
    nav_links = []
    files: dict[str, str] = {}
    for i, chapter in enumerate(chapters, start=1):
        name = f"chapter{i:03d}.xhtml"
        files[name] = render_chapter(chapter, lang)
        manifest_items.append(
            f'<item id="ch{i}" href="{name}" media-type="application/xhtml+xml"/>'
        )
        spine_items.append(f'<itemref idref="ch{i}"/>')
        nav_links.append(
            f'<li><a href="{name}">{esc(chapter.get("title", f"Chapter {i}"))}</a></li>'
        )

    nav = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{esc(lang)}">
<head><title>Contents</title></head>
<body><nav epub:type="toc"><h1>Contents</h1><ol>{''.join(nav_links)}</ol></nav></body></html>
"""
    files["nav.xhtml"] = nav
    files["style.css"] = CSS

    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:intensive-reader:{esc(title)}</dc:identifier>
<dc:title>{esc(title)} (Intensive Reading Edition)</dc:title>
<dc:creator>{esc(author)}</dc:creator>
<dc:language>{esc(lang)}</dc:language>
<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
</metadata>
<manifest>
<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="css" href="style.css" media-type="text/css"/>
{''.join(manifest_items)}
</manifest>
<spine>{''.join(spine_items)}</spine>
</package>
"""
    container = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""

    with zipfile.ZipFile(out_path, "w") as zf:
        # EPUB spec: mimetype first, stored uncompressed.
        zf.writestr(
            zipfile.ZipInfo("mimetype"),
            "application/epub+zip",
            compress_type=zipfile.ZIP_STORED,
        )
        zf.writestr("META-INF/container.xml", container, zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", opf, zipfile.ZIP_DEFLATED)
        for name, content in files.items():
            zf.writestr(f"OEBPS/{name}", content, zipfile.ZIP_DEFLATED)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="annotated JSON file")
    parser.add_argument("-o", "--output", help="output EPUB path")
    args = parser.parse_args(argv)

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    out = Path(args.output) if args.output else Path(args.input).with_suffix(".epub")
    build_epub(data, out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
