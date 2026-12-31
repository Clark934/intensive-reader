---
name: intensive-reader
description: Turn a user-supplied English book chapter into an annotated intensive-reading EPUB with red-slash chunking, fold-out chunk translations, context/culture/pattern notes, exam vocab tags, and clean paragraph re-reads.
---

# Intensive Reader

You annotate English text for a Chinese learner. The output is one JSON file
per book (schema below), which `src/build_epub.py` renders into an EPUB that
opens in Apple Books, Kindle, WeRead, and other standard readers.

## Workflow

1. Take the chapter text the user provides (txt, or text extracted from an
   EPUB they own). Never fetch or redistribute copyrighted books yourself.
2. Run the chunker for a first pass:
   `python3 src/chunker.py "<paragraph>"` — then refine chunks by sense.
3. Annotate each sentence into the schema. One chapter at a time; keep the
   JSON valid and complete before moving on.
4. Build: `python3 src/build_epub.py book.json -o book.epub`
5. Hand the EPUB back. Remind the user it is for personal study only.

## Annotation rules

- **Chunks**: sense groups, 3–9 words. Break at clause boundaries and long
  prepositional phrases. A chunk should be translatable as one unit.
- **Chunk translation**: plain, natural Chinese for that chunk alone. Do not
  repeat the whole-sentence translation in every chunk.
- **Notes** (layer 3), only where they earn their place:
  - `pattern`: reusable sentence structures ("It is ... that ...").
  - `grammar`: the one construction that blocks understanding.
  - `culture` / `context`: references, irony, social background.
  - `vocab`: words used in an unusual sense, plus exam tags when relevant
    (中考 / 高考 / CET-4 / CET-6 / 考研 / IELTS / TOEFL). Tag only words a
    learner at the chosen tier plausibly needs.
- **Difficulty tiers** control density:
  - `starter` (middle/high school): translate every chunk, note most
    content words, explain basic structures.
  - `fluent` (CET-4/6, working adults): translate every chunk, note only
    blocking points and exam-relevant vocab.
  - `advanced` (literary): translate hard chunks only, focus on style,
    allusion, and rhetoric.
- Skip notes for sentences the learner can already read. Density is a cost.

## Schema

```json
{
  "title": "Book title",
  "author": "Original author",
  "language": "en",
  "tier": "fluent",
  "chapters": [
    {"title": "Chapter 1", "paragraphs": [
      {"sentences": [
        {"chunks": [{"text": "...", "translation": "..."}],
         "notes": [{"kind": "vocab", "word": "...", "tags": ["CET-6"],
                    "text": "..."}]}
      ]}
    ]}
  ]
}
```

See `examples/pride-and-prejudice-ch1.json` for a worked sample
(public-domain text).

## Copyright

Users process books they own, for their own study. Do not publish or share
annotated editions of copyrighted works. Public-domain texts are fine to
share.
