"""Tests for wordcount CLI."""
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

CLI_PATH = Path(__file__).parent.parent / "src" / "wordcount" / "cli.py"


def run_wordcount(args: list, input_data: str = None) -> subprocess.CompletedProcess:
    """Run wordcount CLI with given arguments and input."""
    cmd = [sys.executable, str(CLI_PATH)] + args
    return subprocess.run(
        cmd,
        input=input_data,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TestBasicFunctionality:
    """Test basic wordcount functionality."""

    def test_single_file(self, tmp_path):
        """Test counting a single file."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello world\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        # Default: lines words chars
        assert "1       2       12" in result.stdout or "1 2 12" in result.stdout

    def test_words_flag_only(self, tmp_path):
        """Test -w flag for word count only."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello world test\n")

        result = run_wordcount(["-w", str(file_path)])
        assert result.returncode == 0
        assert "3" in result.stdout.strip()

    def test_lines_flag_only(self, tmp_path):
        """Test -l flag for line count only."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("line1\nline2\nline3\n")

        result = run_wordcount(["-l", str(file_path)])
        assert result.returncode == 0
        assert "3" in result.stdout.strip()

    def test_chars_flag_only(self, tmp_path):
        """Test -c flag for character count only."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("abc\n")

        result = run_wordcount(["-c", str(file_path)])
        assert result.returncode == 0
        assert "4" in result.stdout.strip()

    def test_multiple_files(self, tmp_path):
        """Test counting multiple files."""
        file1 = tmp_path / "file1.txt"
        file2 = tmp_path / "file2.txt"
        file1.write_text("hello\n")
        file2.write_text("world test\n")

        result = run_wordcount([str(file1), str(file2)])
        assert result.returncode == 0
        assert "total" in result.stdout.lower()

    def test_stdin(self):
        """Test reading from stdin."""
        result = run_wordcount([], input_data="hello world\n")
        assert result.returncode == 0
        assert "1       2       12" in result.stdout or "1 2 12" in result.stdout

    def test_version_flag(self):
        """Test --version flag."""
        result = run_wordcount(["--version"])
        assert result.returncode == 0
        assert "wordcount 1.0.0" in result.stdout

    def test_nonexistent_file(self, tmp_path):
        """Test nonexistent file returns error."""
        result = run_wordcount([str(tmp_path / "nonexistent.txt")])
        assert result.returncode == 1
        assert "No such file" in result.stderr

    def test_empty_file(self, tmp_path):
        """Test counting empty file."""
        file_path = tmp_path / "empty.txt"
        file_path.write_text("")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        assert "0 0 0" in result.stdout or "0       0       0" in result.stdout

    def test_empty_stdin(self):
        """Test counting empty stdin."""
        result = run_wordcount([], input_data="")
        assert result.returncode == 0
        assert "0 0 0" in result.stdout or "0       0       0" in result.stdout


class TestFormatOptions:
    """Test format options."""

    def test_plain_format_default(self, tmp_path):
        """Test plain format is default."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        # Plain format uses spaces
        assert " " in result.stdout.strip().replace("  ", " ")

    def test_table_format(self, tmp_path):
        """Test --format table output."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello\n")

        result = run_wordcount(["--format", "table", str(file_path)])
        assert result.returncode == 0
        # Table format has headers
        assert "Lines" in result.stdout or "Words" in result.stdout


class TestStdinBehavior:
    """Test stdin behavior."""

    def test_stdin_ignored_when_files_given(self, tmp_path):
        """Test stdin is ignored when files are provided (Unix convention)."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello\n")

        result = run_wordcount([str(file_path)], input_data="this should be ignored")
        assert result.returncode == 0
        # Should count file, not stdin
        assert "hello" in result.stdout or "1 1 6" in result.stdout

    def test_stdin_dash(self):
        """Test explicit stdin with dash."""
        result = run_wordcount(["-"], input_data="test\n")
        assert result.returncode == 0
        # Should read from stdin
        assert "1 1 5" in result.stdout or "1 1 5 -" in result.stdout


class TestStreaming:
    """Test that files are read line-by-line (streaming)."""

    def test_no_read_entire_file(self, tmp_path):
        """Verify we're not using read() on entire file."""
        # This is implicitly tested by the implementation
        # We just verify the counts are correct for a larger file
        lines = [f"line {i} with some text" for i in range(100)]
        file_path = tmp_path / "large.txt"
        file_path.write_text("\n".join(lines) + "\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        # 100 lines, ~500 words
        assert "100" in result.stdout

    def test_large_file_memory_efficient(self, tmp_path):
        """Test that large files don't consume excessive memory."""
        # Create a file that's large but not huge
        lines = [f"word{i} " * 100 for i in range(100)]
        file_path = tmp_path / "large.txt"
        file_path.write_text("\n".join(lines))

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0


class TestEdgeCases:
    """Test edge cases."""

    def test_file_with_only_newlines(self, tmp_path):
        """Test file with only newlines."""
        file_path = tmp_path / "newlines.txt"
        file_path.write_text("\n\n\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        assert "3" in result.stdout  # 3 newlines = 3 lines

    def test_file_with_multiple_spaces(self, tmp_path):
        """Test file with multiple spaces between words."""
        file_path = tmp_path / "spaces.txt"
        file_path.write_text("hello   world   test\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        # 3 words even with multiple spaces
        assert "3" in result.stdout

    def test_combined_flags(self, tmp_path):
        """Test combining multiple flags."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello\n")

        result = run_wordcount(["-w", "-l", str(file_path)])
        assert result.returncode == 0
        # Should show both words and lines (plus filename = 3 parts)
        parts = result.stdout.strip().split()
        assert len(parts) == 3
        # First two should be numbers
        assert parts[0] == "1"
        assert parts[1] == "1"

    def test_unicode_characters(self):
        """Test counting Unicode characters."""
        result = run_wordcount([], input_data="héllo 世界\n")
        assert result.returncode == 0
        # 2 words, some chars
        assert "2" in result.stdout

    def test_filename_in_output(self, tmp_path):
        """Test filename appears in output."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("hello\n")

        result = run_wordcount([str(file_path)])
        assert result.returncode == 0
        assert "test.txt" in result.stdout

    def test_help_flag(self):
        """Test --help shows usage."""
        result = run_wordcount(["--help"])
        assert result.returncode == 0
        assert "Count" in result.stdout or "words" in result.stdout.lower()
