"""Heuristic sentence chunker for intensive reading.

Splits long English sentences into sense groups (chunks) so a learner can
read phrase by phrase. This is a first pass: an AI agent (see SKILL.md) or a
human editor refines the result. Pure standard library.
"""

from __future__ import annotations

import re

# Words that typically start a new chunk when they appear mid-sentence.
BREAK_BEFORE = {
    "which", "who", "whom", "whose", "where", "when", "while", "because",
    "although", "though", "if", "unless", "until", "since", "so", "but",
    "and", "or", "nor", "yet", "that", "as", "than", "whether", "before",
    "after", "once", "whereas", "however", "therefore", "meanwhile",
}

# Prepositions that often head a trailing phrase worth its own chunk.
PREPOSITIONS = {
    "in", "on", "at", "to", "for", "with", "from", "by", "of", "into",
    "through", "during", "before", "after", "above", "below", "between",
    "under", "over", "against", "without", "within", "upon", "about",
}

MAX_CHUNK_WORDS = 9
MIN_CHUNK_WORDS = 3


def split_sentences(paragraph: str) -> list[str]:
    """Split a paragraph into sentences, keeping terminal punctuation."""
    text = " ".join(paragraph.split())
    if not text:
        return []
    # Protect common abbreviations from being treated as sentence ends.
    protected = re.sub(
        r"\b(Mr|Mrs|Ms|Dr|St|vs|etc|e\.g|i\.e)\.",
        lambda m: m.group(0).replace(".", "\x00"),
        text,
    )
    parts = re.split(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])", protected)
    return [p.replace("\x00", ".").strip() for p in parts if p.strip()]


def _word(token: str) -> str:
    return re.sub(r"[^A-Za-z']", "", token).lower()


def chunk_sentence(sentence: str) -> list[str]:
    """Split one sentence into sense-group chunks.

    Rules, in order: commas/semicolons/colons and dashes are hard breaks;
    clause starters and long prepositional phrases are soft breaks used to
    keep chunks under MAX_CHUNK_WORDS. Short trailing fragments merge back.
    """
    tokens = sentence.split()
    if len(tokens) <= MAX_CHUNK_WORDS:
        return [sentence.strip()]

    chunks: list[list[str]] = []
    current: list[str] = []

    for i, token in enumerate(tokens):
        word = _word(token)
        starts_clause = word in BREAK_BEFORE and len(current) >= MIN_CHUNK_WORDS
        long_prep = (
            word in PREPOSITIONS
            and len(current) >= MAX_CHUNK_WORDS - 2
            and len(tokens) - i >= MIN_CHUNK_WORDS
        )
        if current and (starts_clause or long_prep):
            chunks.append(current)
            current = []
        current.append(token)
        if token.endswith((",", ";", ":", "—", "–")) and len(current) >= 2:
            chunks.append(current)
            current = []

    if current:
        if chunks and len(current) < MIN_CHUNK_WORDS:
            chunks[-1].extend(current)
        else:
            chunks.append(current)

    # Merge any remaining tiny chunks into their neighbour.
    merged: list[list[str]] = []
    for chunk in chunks:
        if merged and len(chunk) < 2:
            merged[-1].extend(chunk)
        else:
            merged.append(chunk)

    return [" ".join(c) for c in merged]


def chunk_paragraph(paragraph: str) -> list[dict]:
    """Return [{'sentence': ..., 'chunks': [...]}, ...] for a paragraph."""
    return [
        {"sentence": s, "chunks": chunk_sentence(s)}
        for s in split_sentences(paragraph)
    ]


if __name__ == "__main__":
    import json
    import sys

    text = sys.stdin.read() if len(sys.argv) < 2 else " ".join(sys.argv[1:])
    print(json.dumps(chunk_paragraph(text), ensure_ascii=False, indent=2))
