"""Unit tests for text_metrics analyzer and CLI."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from text_metrics import analyze_text, format_json, format_markdown, format_text
from text_metrics.cli import main as cli_main


class AnalyzerTests(unittest.TestCase):
    def test_empty_input(self) -> None:
        report = analyze_text("")
        self.assertEqual(report.characters, 0)
        self.assertEqual(report.lines, 0)
        self.assertEqual(report.paragraphs, 0)
        self.assertEqual(report.sentences, 0)
        self.assertEqual(report.words, 0)
        self.assertEqual(report.unique_words, 0)
        self.assertEqual(report.lexical_diversity, 0.0)
        self.assertEqual(report.reading_time_minutes, 0.0)
        self.assertEqual(report.top_words, [])

    def test_english_metrics_and_stopword_filtering(self) -> None:
        sample = (
            "The quick brown fox jumps over the lazy dog.\n"
            "The dog laughed!\n\n"
            "Quick thinking helps every quick coder."
        )
        report = analyze_text(sample, top_n=3, wpm=100)
        self.assertEqual(report.paragraphs, 2)
        self.assertEqual(report.sentences, 3)
        self.assertEqual(report.words, 18)
        self.assertEqual(report.top_words[0], ("quick", 3))
        self.assertNotIn("the", dict(report.top_words))
        self.assertEqual(report.reading_time_minutes, 0.2)

        with_stopwords = analyze_text(sample, top_n=1, exclude_stopwords=False)
        self.assertEqual(with_stopwords.top_words, [("the", 3)])

    def test_unicode_persian_text(self) -> None:
        sample = "سلام دنیا! این یک آزمایش کوتاه است. دنیا زیباست؟"
        report = analyze_text(sample, top_n=2)
        self.assertEqual(report.sentences, 3)
        self.assertEqual(report.words, 9)
        self.assertEqual(report.top_words[0], ("دنیا", 2))

    def test_invalid_parameters_raise(self) -> None:
        with self.assertRaises(ValueError):
            analyze_text("hello", top_n=-1)
        with self.assertRaises(ValueError):
            analyze_text("hello", wpm=0)

    def test_formatters(self) -> None:
        report = analyze_text("Clean code wins. Clean tests win.", top_n=2)
        text_out = format_text(report, source="sample.txt")
        self.assertIn("Source: sample.txt", text_out)
        self.assertIn("Words: 6 (5 unique)", text_out)

        md_out = format_markdown(report, source="sample.txt")
        self.assertIn("# Text Metrics: `sample.txt`", md_out)
        self.assertIn("| Words | 6 |", md_out)

        json_payload = json.loads(format_json(report, source="sample.txt"))
        self.assertEqual(json_payload["source"], "sample.txt")
        self.assertEqual(json_payload["words"], 6)
        self.assertEqual(json_payload["top_words"][0]["word"], "clean")


class CliTests(unittest.TestCase):
    def test_cli_reads_file_as_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample_path = Path(tmpdir) / "notes.txt"
            sample_path.write_text("Alpha beta alpha gamma.", encoding="utf-8")

            stdout = io.StringIO()
            with redirect_stdout(stdout):
                exit_code = cli_main([str(sample_path), "--format", "json", "--top", "2"])

            self.assertEqual(exit_code, 0)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["words"], 4)
            self.assertEqual(payload["top_words"][0], {"word": "alpha", "count": 2})

    def test_cli_missing_file_returns_error(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            exit_code = cli_main(["does-not-exist-anywhere.txt"])
        self.assertEqual(exit_code, 1)
        self.assertIn("file not found", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
