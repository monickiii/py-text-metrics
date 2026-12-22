"""Core text analysis logic supporting Unicode words and multiple output formats."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import json
import math
import re

WORD_PATTERN = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*", re.UNICODE)
SENTENCE_SPLIT_PATTERN = re.compile(r"[.!?؟]+(?:\s+|$)")

DEFAULT_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "was",
        "were",
        "will",
        "with",
    }
)


@dataclass(frozen=True)
class TextReport:
    """Summary metrics computed for a piece of text."""

    characters: int
    characters_no_spaces: int
    lines: int
    paragraphs: int
    sentences: int
    words: int
    unique_words: int
    lexical_diversity: float
    avg_word_length: float
    avg_words_per_sentence: float
    reading_time_minutes: float
    top_words: list[tuple[str, int]]

    def to_dict(self) -> dict[str, object]:
        """Serialize the report to a JSON-compatible dictionary."""
        data = asdict(self)
        data["top_words"] = [
            {"word": word, "count": count} for word, count in self.top_words
        ]
        return data


def tokenize_words(text: str) -> list[str]:
    """Extract normalized Unicode words from text."""
    return [match.group(0).casefold() for match in WORD_PATTERN.finditer(text)]


def count_paragraphs(text: str) -> int:
    """Count non-empty paragraphs separated by one or more blank lines."""
    stripped = text.strip()
    if not stripped:
        return 0
    blocks = re.split(r"\r?\n\s*\r?\n", stripped)
    return sum(1 for block in blocks if block.strip())


def count_sentences(text: str) -> int:
    """Estimate sentence count across ASCII and Arabic/Persian punctuation."""
    stripped = text.strip()
    if not stripped:
        return 0
    chunks = [chunk.strip() for chunk in SENTENCE_SPLIT_PATTERN.split(stripped)]
    non_empty = [chunk for chunk in chunks if WORD_PATTERN.search(chunk)]
    return max(1, len(non_empty)) if WORD_PATTERN.search(stripped) else 0


def analyze_text(
    text: str,
    *,
    top_n: int = 10,
    wpm: int = 200,
    exclude_stopwords: bool = True,
    stopwords: frozenset[str] = DEFAULT_STOPWORDS,
) -> TextReport:
    """Compute structural, lexical, and frequency metrics for the given text."""
    if top_n < 0:
        raise ValueError("top_n must be zero or positive")
    if wpm <= 0:
        raise ValueError("wpm must be greater than zero")

    normalized_text = text.replace("\r\n", "\n")
    tokens = tokenize_words(normalized_text)
    word_count = len(tokens)
    unique_count = len(set(tokens))
    line_count = len(normalized_text.split("\n")) if normalized_text else 0
    paragraph_count = count_paragraphs(normalized_text)
    sentence_count = count_sentences(normalized_text)

    if exclude_stopwords:
        filtered = [token for token in tokens if token not in stopwords]
    else:
        filtered = tokens

    top_words = Counter(filtered).most_common(top_n) if top_n > 0 else []

    avg_word_length = (
        round(sum(len(token) for token in tokens) / word_count, 2)
        if word_count
        else 0.0
    )
    avg_words_per_sentence = (
        round(word_count / sentence_count, 2) if sentence_count else 0.0
    )
    lexical_diversity = round(unique_count / word_count, 3) if word_count else 0.0
    reading_time_minutes = (
        round(math.ceil((word_count / wpm) * 10) / 10, 1) if word_count else 0.0
    )

    return TextReport(
        characters=len(normalized_text),
        characters_no_spaces=sum(1 for ch in normalized_text if not ch.isspace()),
        lines=line_count,
        paragraphs=paragraph_count,
        sentences=sentence_count,
        words=word_count,
        unique_words=unique_count,
        lexical_diversity=lexical_diversity,
        avg_word_length=avg_word_length,
        avg_words_per_sentence=avg_words_per_sentence,
        reading_time_minutes=reading_time_minutes,
        top_words=top_words,
    )


def format_text(report: TextReport, source: str = "input") -> str:
    """Render a report as readable plain text."""
    lines = [
        f"Source: {source}",
        f"Characters: {report.characters} ({report.characters_no_spaces} without whitespace)",
        f"Lines: {report.lines}",
        f"Paragraphs: {report.paragraphs}",
        f"Sentences: {report.sentences}",
        f"Words: {report.words} ({report.unique_words} unique)",
        f"Lexical diversity: {report.lexical_diversity:.3f}",
        f"Average word length: {report.avg_word_length:.2f}",
        f"Average words per sentence: {report.avg_words_per_sentence:.2f}",
        f"Estimated reading time: {report.reading_time_minutes:.1f} min",
    ]
    if report.top_words:
        lines.append("Top words:")
        for word, count in report.top_words:
            lines.append(f"  - {word}: {count}")
    return "\n".join(lines)


def format_markdown(report: TextReport, source: str = "input") -> str:
    """Render a report as GitHub-flavored Markdown tables."""
    lines = [
        f"# Text Metrics: `{source}`",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Characters | {report.characters} |",
        f"| Characters (no whitespace) | {report.characters_no_spaces} |",
        f"| Lines | {report.lines} |",
        f"| Paragraphs | {report.paragraphs} |",
        f"| Sentences | {report.sentences} |",
        f"| Words | {report.words} |",
        f"| Unique words | {report.unique_words} |",
        f"| Lexical diversity | {report.lexical_diversity:.3f} |",
        f"| Avg word length | {report.avg_word_length:.2f} |",
        f"| Avg words per sentence | {report.avg_words_per_sentence:.2f} |",
        f"| Reading time (min) | {report.reading_time_minutes:.1f} |",
    ]
    if report.top_words:
        lines.extend(["", "## Top Words", "", "| Word | Count |", "| --- | ---: |"])
        for word, count in report.top_words:
            lines.append(f"| {word} | {count} |")
    return "\n".join(lines)


def format_json(report: TextReport, source: str = "input") -> str:
    """Render a report as formatted JSON."""
    payload = {"source": source, **report.to_dict()}
    return json.dumps(payload, indent=2, ensure_ascii=False)
