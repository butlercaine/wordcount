#!/usr/bin/env python3
"""Word count CLI using argparse."""
import argparse
import sys
from pathlib import Path

from wordcount.counter import (
    CountResult,
    compute_total,
    count_file,
    count_stdin,
    format_plain,
    format_table,
)


VERSION = "wordcount 1.0.0"


def parse_args() -> argparse.Namespace:
    """Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog="wordcount",
        description="Count lines, words, and characters in text files.",
    )

    parser.add_argument(
        "files",
        nargs="*",
        metavar="FILE",
        help="Files to count (default: stdin)",
    )

    parser.add_argument(
        "-w",
        "--words",
        action="store_true",
        help="Count words",
    )

    parser.add_argument(
        "-l",
        "--lines",
        action="store_true",
        help="Count lines",
    )

    parser.add_argument(
        "-c",
        "--chars",
        action="store_true",
        help="Count characters",
    )

    parser.add_argument(
        "--format",
        choices=["table", "plain"],
        default="plain",
        help="Output format: 'table' for aligned columns, 'plain' for space-separated (default: plain)",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=VERSION,
    )

    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    """Validate command line arguments.

    Args:
        args: Parsed arguments

    Raises:
        SystemExit: If validation fails (exit code 2)
    """
    # If no flags specified, show all
    if not args.words and not args.lines and not args.chars:
        args.words = True
        args.lines = True
        args.chars = True


def print_results(
    results: list[CountResult],
    format_type: str,
    show_lines: bool,
    show_words: bool,
    show_chars: bool,
) -> None:
    """Print results in the specified format.

    Args:
        results: List of CountResult objects
        format_type: "table" or "plain"
        show_lines: Show line count
        show_words: Show word count
        show_chars: Show char count
    """
    if format_type == "table":
        output = format_table(results, show_lines, show_words, show_chars)
    else:
        lines = []
        for result in results:
            lines.append(format_plain(result, show_lines, show_words, show_chars))
        output = "\n".join(lines)

    print(output)


def main() -> int:
    """Main entry point.

    Returns:
        Exit code: 0 for success, 1 for file errors
    """
    args = parse_args()

    # Validate args
    validate_args(args)

    # Get flags
    show_lines = args.lines
    show_words = args.words
    show_chars = args.chars
    format_type = args.format

    if not args.files:
        # Read from stdin
        result = count_stdin()
        print_results([result], format_type, show_lines, show_words, show_chars)
        return 0

    results = []
    for filepath in args.files:
        if filepath == "-":
            # Explicit stdin
            result = count_stdin()
            results.append(result)
            continue

        path = Path(filepath)
        if not path.exists():
            print(f"wordcount: {filepath}: No such file or directory", file=sys.stderr)
            continue

        result = count_file(path)
        results.append(result)

    if not results:
        # All files were missing
        return 1

    # Print individual file results
    print_results(results, format_type, show_lines, show_words, show_chars)

    # Print total if multiple files
    if len(results) > 1:
        total = compute_total(results)
        if format_type == "table":
            # Add separator before total
            print()
            # Get column widths for total row
            widths = []
            if show_lines:
                widths.append(len(str(total.lines)))
            if show_words:
                widths.append(len(str(total.words)))
            if show_chars:
                widths.append(len(str(total.chars)))
            widths.append(5)  # "total"
            row = "  ".join(str(total.lines).rjust(widths[0]) if show_lines else "" for _ in ([0] if show_lines else []))
            # Simpler: just print plain format for total in table mode
            total_line = format_plain(total, show_lines, show_words, show_chars)
            print(total_line)
        else:
            total_line = format_plain(total, show_lines, show_words, show_chars)
            print(total_line)

    return 0


if __name__ == "__main__":
    sys.exit(main())
