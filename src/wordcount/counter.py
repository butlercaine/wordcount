"""Counter logic with streaming support for wordcount."""
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO


@dataclass
class CountResult:
    """Result of counting lines, words, and characters."""
    lines: int
    words: int
    chars: int
    filename: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "lines": self.lines,
            "words": self.words,
            "chars": self.chars,
            "filename": self.filename,
        }


def count_lines_streaming(stream: TextIO) -> CountResult:
    """Count lines, words, and characters from a text stream.

    Uses line-by-line streaming for memory efficiency.
    Does NOT use read() on the entire file.

    Args:
        stream: Text stream to count (file or stdin)

    Returns:
        CountResult with counts
    """
    lines_count = 0
    words_count = 0
    chars_count = 0

    for line in stream:
        # Count characters (including newline)
        chars_count += len(line)

        # Count words (split on whitespace)
        words_count += len(line.split())

        # Count lines
        lines_count += 1

    return CountResult(
        lines=lines_count,
        words=words_count,
        chars=chars_count,
    )


def count_file(path: Path) -> CountResult:
    """Count words/lines/chars in a file using streaming.

    Args:
        path: Path to file

    Returns:
        CountResult
    """
    with open(path, 'r', encoding='utf-8') as f:
        result = count_lines_streaming(f)
        result.filename = str(path)
        return result


def count_stdin() -> CountResult:
    """Count words/lines/chars from stdin.

    Returns:
        CountResult
    """
    result = count_lines_streaming(sys.stdin)
    result.filename = ""
    return result


def format_plain(result: CountResult, show_lines: bool, show_words: bool, show_chars: bool) -> str:
    """Format result as plain output: {lines} {words} {chars} {filename}

    Args:
        result: CountResult to format
        show_lines: Include line count
        show_words: Include word count
        show_chars: Include char count

    Returns:
        Formatted string
    """
    parts = []
    if show_lines:
        parts.append(str(result.lines))
    if show_words:
        parts.append(str(result.words))
    if show_chars:
        parts.append(str(result.chars))

    output = " ".join(parts)

    if result.filename:
        output += f" {result.filename}"

    return output


def format_table(results: list[CountResult], show_lines: bool, show_words: bool, show_chars: bool) -> str:
    """Format results as ASCII-aligned table.

    Args:
        results: List of CountResult objects
        show_lines: Include line count column
        show_words: Include word count column
        show_chars: Include char count column

    Returns:
        Formatted table string
    """
    # Build column headers and data
    headers = []
    if show_lines:
        headers.append("Lines")
    if show_words:
        headers.append("Words")
    if show_chars:
        headers.append("Chars")
    headers.append("Filename")

    rows = []
    for result in results:
        row = []
        if show_lines:
            row.append(str(result.lines))
        if show_words:
            row.append(str(result.words))
        if show_chars:
            row.append(str(result.chars))
        row.append(result.filename if result.filename else "-")
        rows.append(row)

    # Calculate column widths
    col_widths = []
    for i, header in enumerate(headers):
        max_width = len(header)
        for row in rows:
            if len(row[i]) > max_width:
                max_width = len(row[i])
        col_widths.append(max_width)

    # Build table
    lines = []

    # Header
    header_row = "  ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    lines.append(header_row)

    # Separator
    separator = "  ".join("-" * w for w in col_widths)
    lines.append(separator)

    # Data rows
    for row in rows:
        data_row = "  ".join(row[i].ljust(col_widths[i]) for i in range(len(row)))
        lines.append(data_row)

    return "\n".join(lines)


def compute_total(results: list[CountResult]) -> CountResult:
    """Compute total counts from multiple files.

    Args:
        results: List of CountResult objects

    Returns:
        CountResult with totals
    """
    return CountResult(
        lines=sum(r.lines for r in results),
        words=sum(r.words for r in results),
        chars=sum(r.chars for r in results),
        filename="total",
    )
