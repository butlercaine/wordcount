# DECISIONS.md — PROJ-2026-0210-wordcount

> Architectural and implementation decisions for the Python wordcount CLI.

## Decision Log

| ID | Date | Decision | Rationale |
|----|------|----------|----------|
| D001 | 2026-02-10 | **Use argparse instead of Click** | argparse is stdlib, sufficient for this scope. No subcommand complexity, just flags. Avoids extra dependency. |
| D002 | 2026-02-10 | **Streaming line-by-line counting** | Uses `for line in f:` iterator, never `read()`. Memory-efficient for large files. |
| D003 | 2026-02-10 | **Plain format: `lines words chars filename`** | Default output format per brief. Space-separated values. Consistent with Unix `wc` but includes filename. |
| D004 | 2026-02-10 | **Table format with `--format table`** | ASCII-aligned columns, no external dependencies. Includes headers for clarity. |
| D005 | 2026-02-10 | **Exit codes: 0=success, 1=file error, 2=invalid args** | Separates infrastructure errors (file not found, permissions) from usage errors (invalid flags). |
| D006 | 2026-02-10 | **Character counting = Python `len()`** | Counts Unicode codepoints, not bytes. Brief specified "Character counting = Python len()". |
| D007 | 2026-02-10 | **Explicit `-` for stdin** | Users must pass `-` as filename to read from stdin: `echo "text" \| wordcount -`. Avoids ambiguous TTY detection. |
| D008 | 2026-02-10 | **Multiple files show per-file + total** | Summary row aggregates all counts when multiple files provided. |
| D009 | 2026-02-10 | **Version string: `wordcount 1.0.0`** | Format: `wordcount X.Y.Z`. Accessed via `--version` flag. |
| D010 | 2026-02-10 | **src-layout for package structure** | `src/wordcount/` package with `pyproject.toml`. Aligns with past projects (mdstrip, jsonlint). |

---

## Implementation Notes

### Library Choices

| Library | Version | Purpose |
|---------|---------|---------|
| argparse | stdlib | CLI argument parsing |
| pytest | >=7.0 | Test runner |

### Patterns Used

- **CountResult dataclass**: Bundles lines, words, chars for clean return values
- **Streaming generator**: `count_file_streaming()` yields counts line-by-line
- **Dataclass for results**: Separates counting logic from CLI presentation

### Deviations from Brief

| Brief Item | Deviation | Resolution |
|------------|-----------|------------|
| CLI name `wordcount` | Initially used `wc` | Fixed by updating `pyproject.toml` entry point |
| Stdin without dash | Initially expected implicit stdin | Fixed by requiring explicit `-` argument |

---

## File Structure

```
src/wordcount/
├── __init__.py       # Package root
├── counter.py        # Streaming count logic, CountResult dataclass
└── cli.py            # argparse CLI, --format, --version
```

---

## Key Files

- **PROJECT_BRIEF.md**: Original requirements
- **TASK_001_RESPONSE.md**: Dev implementation notes
- **tests/test_wordcount.py**: 22 tests, streaming + edge cases

---

*Last updated: 2026-02-10*
