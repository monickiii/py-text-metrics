# py-text-metrics

A lightweight, zero-dependency Python CLI and library for computing basic text statistics and exporting reports as plain text, Markdown, or JSON.

## Features

- Character, whitespace-free character, line, paragraph, sentence, word, and unique word counts
- Unicode-aware tokenization (works with English, Persian/Arabic, and mixed-language text)
- Lexical diversity (type-token ratio), average word length, and average words per sentence
- Configurable reading-time estimate (words per minute)
- Top-N word frequency ranking with optional stopword filtering
- Output in plain text, GitHub-flavored Markdown tables, or JSON
- Standard library only — no third-party runtime dependencies

## Requirements

- Python 3.10 or newer

## Installation

```bash
git clone https://github.com/monickiii/py-text-metrics.git
cd py-text-metrics
pip install .
```

You can also run it directly without installing by pointing `PYTHONPATH` to `src`:

```bash
PYTHONPATH=src python -m text_metrics.cli README.md
```

## Usage

Analyze a file:

```bash
text-metrics README.md
```

Export as Markdown or JSON:

```bash
text-metrics README.md --format markdown --top 5
text-metrics README.md --format json --wpm 220
```

Read from standard input:

```bash
echo "Clean code matters. Clean tests matter." | text-metrics - --keep-stopwords
```

Use as a Python library:

```python
from text_metrics import analyze_text, format_markdown

report = analyze_text("Simple tools are easy to test and maintain.", top_n=5)
print(format_markdown(report, source="example"))
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

Released under the [MIT License](LICENSE).
