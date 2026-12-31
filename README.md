# Intensive Reader

![Intensive Reader](assets/hero.svg)

**Turn any English book you own into an annotated intensive-reading EPUB.**
Free and open source. No book list, no paywall, no account.

Long sentences get red-slash chunk marks. Each sentence folds out in three
layers: the original, chunk-by-chunk translation, and context / culture /
sentence-pattern notes. Every paragraph ends with a clean re-read — the same
text again with no marks, so you finish the paragraph actually reading.

## How it works

1. **You bring the book.** A chapter of plain text from a book you own.
2. **An AI agent annotates it** following [SKILL.md](SKILL.md): chunking,
   translations, notes, exam vocab tags (CET-4/6, IELTS, TOEFL, 考研…).
   Works with any agent that can read a skill file and run Python.
3. **The builder renders an EPUB** (stdlib-only Python, no dependencies):

```bash
python3 src/build_epub.py book.json -o book.epub
```

Open it in Apple Books, Kindle, WeRead, or any standard reader. Fold-outs
use native `<details>`, so they work offline with no JavaScript.

A heuristic chunker gives the agent a first pass:

```bash
python3 src/chunker.py "It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife."
```

## Difficulty tiers

| Tier | For | Density |
|---|---|---|
| `starter` | Middle / high school | Every chunk translated, most content words noted |
| `fluent` | CET-4/6, working adults | Every chunk translated, only blocking points noted |
| `advanced` | Literary reading | Hard chunks only, style and allusion focus |

## Example

`examples/pride-and-prejudice-ch1.json` is a worked sample (public-domain
text) and `examples/pride-and-prejudice-ch1.epub` is the built result.
Rebuild it with:

```bash
python3 src/build_epub.py examples/pride-and-prejudice-ch1.json -o examples/pride-and-prejudice-ch1.epub
```

## Tests

```bash
python3 -m unittest discover tests
```

## Copyright

Process books you own, for your own study. Do not publish or share annotated
editions of copyrighted works. Public-domain texts are fine to share.

## License

MIT. See [LICENSE](LICENSE).

[中文说明](README.zh-CN.md)
