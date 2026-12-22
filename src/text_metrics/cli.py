"""Command-line interface for py-text-metrics."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .analyzer import analyze_text, format_json, format_markdown, format_text

FORMATTERS = {
    "text": format_text,
    "markdown": format_markdown,
    "json": format_json,
}


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the text-metrics CLI."""
    parser = argparse.ArgumentParser(
        prog="text-metrics",
        description="Analyze text from a file or stdin and print summary metrics.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        help="Path to a UTF-8 text file. Reads from stdin when omitted or '-'.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of most frequent words to include (default: 10).",
    )
    parser.add_argument(
        "--wpm",
        type=int,
        default=200,
        help="Reading speed in words per minute (default: 200).",
    )
    parser.add_argument(
        "--format",
        choices=tuple(FORMATTERS),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--keep-stopwords",
        action="store_true",
        help="Include common English stopwords in top word counts.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.path is None or args.path == "-":
        source = "stdin"
        text = sys.stdin.read()
    else:
        file_path = Path(args.path)
        if not file_path.is_file():
            print(f"error: file not found: {file_path}", file=sys.stderr)
            return 1
        source = str(file_path)
        text = file_path.read_text(encoding="utf-8")

    try:
        report = analyze_text(
            text,
            top_n=args.top,
            wpm=args.wpm,
            exclude_stopwords=not args.keep_stopwords,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    formatter = FORMATTERS[args.format]
    print(formatter(report, source=source))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
