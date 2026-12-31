import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from build_epub import build_epub, validate  # noqa: E402
from chunker import chunk_paragraph, chunk_sentence, split_sentences  # noqa: E402

EXAMPLE = (
    Path(__file__).resolve().parent.parent
    / "examples"
    / "pride-and-prejudice-ch1.json"
)


class TestChunker(unittest.TestCase):
    def test_split_sentences_keeps_abbreviations(self):
        text = "Mr. Bennet replied that he had not. His wife smiled."
        self.assertEqual(len(split_sentences(text)), 2)

    def test_short_sentence_stays_whole(self):
        self.assertEqual(chunk_sentence("She laughed."), ["She laughed."])

    def test_long_sentence_chunks_at_clause(self):
        s = ("It is a truth universally acknowledged, that a single man "
             "in possession of a good fortune, must be in want of a wife.")
        chunks = chunk_sentence(s)
        self.assertGreater(len(chunks), 1)
        self.assertEqual(" ".join(chunks), s)

    def test_chunk_paragraph_shape(self):
        out = chunk_paragraph("One sentence here. Another one follows it now.")
        self.assertEqual(len(out), 2)
        self.assertIn("chunks", out[0])


class TestEpub(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_validate_example(self):
        validate(self.data)

    def test_validate_rejects_bad_tier(self):
        bad = dict(self.data, tier="impossible")
        with self.assertRaises(ValueError):
            validate(bad)

    def test_epub_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_epub(self.data, Path(tmp) / "book.epub")
            with zipfile.ZipFile(out) as zf:
                names = zf.namelist()
                self.assertEqual(names[0], "mimetype")
                info = zf.getinfo("mimetype")
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                self.assertEqual(
                    zf.read("mimetype"), b"application/epub+zip"
                )
                self.assertIn("META-INF/container.xml", names)
                self.assertIn("OEBPS/content.opf", names)
                chapter = zf.read("OEBPS/chapter001.xhtml").decode("utf-8")
                self.assertIn('class="slash"', chapter)
                self.assertIn("<details>", chapter)
                self.assertIn("CLEAN RE-READ", chapter)
                self.assertIn("CET-6", chapter)


if __name__ == "__main__":
    unittest.main()
