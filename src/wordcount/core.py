"""Core word count logic with streaming support."""
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, TextIO


@dataclass
class WordCountResult:
    """Result of word count analysis."""
    bytes: int
    chars: int
    lines: int
    max_line_length: int
    words: int

    def __str__(self) -> str:
        """Format as ASCII table row."""
        return f"{self.lines:>8}{self.words:>8}{self.chars:>8}{self.bytes:>8}{self.max_line_length:>8}"


class WordCounter:
    """Word counter with streaming support for large files."""

    def __init__(self, stream: TextIO):
        """Initialize counter with a text stream.

        Args:
            stream: Text stream to count (file or stdin)
        """
        self.stream = stream

    def count(self) -> WordCountResult:
        """Count bytes, chars, lines, and words from stream.

        Uses line-by-line streaming for memory efficiency.

        Returns:
            WordCountResult with counts
        """
        bytes_count = 0
        chars_count = 0
        lines_count = 0
        max_line_length = 0
        words_count = 0

        for line in self.stream:
            # Bytes count (raw line bytes)
            line_bytes = line.encode('utf-8') if isinstance(line, str) else line
            bytes_count += len(line_bytes)

            # Characters count (Unicode aware)
            chars_count += len(line)

            # Lines count
            lines_count += 1

            # Max line length
            line_len = len(line.rstrip('\n\r'))
            if line_len > max_line_length:
                max_line_length = line_len

            # Words count (split on whitespace)
            words = line.split()
            words_count += len(words)

        return WordCountResult(
            bytes=bytes_count,
            chars=chars_count,
            lines=lines_count,
            max_line_length=max_line_length,
            words=words_count,
        )


def count_file(path: Path) -> WordCountResult:
    """Count words/bytes/chars in a file using streaming.

    Args:
        path: Path to file

    Returns:
        WordCountResult
    """
    with open(path, 'r', encoding='utf-8') as f:
        counter = WordCounter(f)
        return counter.count()


def count_stdin() -> WordCountResult:
    """Count words/bytes/chars from stdin.

    Returns:
        WordCountResult
    """
    counter = WordCounter(sys.stdin)
    return counter.count()


def stream_lines(path: Path) -> Iterator[str]:
    """Generator to stream lines from a file one at a time.

    Memory-efficient for very large files.

    Args:
        path: Path to file

    Yields:
        Lines from file
    """
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            yield line


def format_table_row(
    count: int,
    show_lines: bool = False,
    show_bytes: bool = False,
    show_chars: bool = False,
    show_words: bool = False,
    show_max_line_length: bool = False,
) -> str:
    """Format a single count value for ASCII table output.

    Args:
        count: The count value
        show_lines: Show line count column
        show_bytes: Show byte count column
        show_chars: Show char count column
        show_words: Show word count column
        show_max_line_length: Show max line length column

    Returns:
        Formatted string for table
    """
    parts = []
    if show_lines:
        parts.append(f"{count.lines:>8}")
    if show_words:
        parts.append(f"{count.words:>8}")
    if show_chars:
        parts.append(f"{count.chars:>8}")
    if show_bytes:
        parts.append(f"{count.bytes:>8}")
    if show_max_line_length:
        parts.append(f"{count.max_line_length:>8}")
    return ''.join(parts)
