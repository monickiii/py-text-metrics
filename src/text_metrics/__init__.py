"""Zero-dependency text statistics and report generation utilities."""

from .analyzer import (
    DEFAULT_STOPWORDS,
    TextReport,
    analyze_text,
    format_json,
    format_markdown,
    format_text,
)

__all__ = [
    "DEFAULT_STOPWORDS",
    "TextReport",
    "analyze_text",
    "format_json",
    "format_markdown",
    "format_text",
]
__version__ = "0.1.0"
