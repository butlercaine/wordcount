# Project Brief: PROJ-2026-0210-wordcount

**Created**: 2026-02-10
**Domain**: Engineering
**Complexity**: 2/5
**Status**: SCOPING → Awaiting Human Operator approval

## Objective
Build a Python CLI tool that counts words, lines, and characters in text files — similar to Unix `wc` but with additional formatting options.

## Scope
### In Scope
- Python 3.9+ CLI accepting one or more file paths as arguments
- Count modes: words (`-w`), lines (`-l`), characters (`-c`), all (default)
- Multiple file support with per-file and total summary
- Stdin support (pipe input when no files given; ignored when files present)
- Plain output (default): space-separated `lines words chars filename` per line, total row for multiple files
- Formatted table output (`--format table`): ASCII-aligned columns (no external dependency)
- `--help` and `--version` (version: 1.0.0) flags
- Exit codes: 0=success, 1=file error, 2=invalid args
- Python package with src-layout, pyproject.toml, entry point
- Character counting = Python `len()` (Unicode codepoints)

### Out of Scope
- Byte counting (distinct from character counting for multibyte)
- Recursive directory walking
- Glob pattern expansion
- Encoding detection (assume UTF-8)
- GUI or web interface

## Success Criteria (Measurable — must be verifiable by QA)
- [ ] `wordcount file.txt` prints lines, words, and characters for the file
- [ ] `wordcount -w file.txt` prints only the word count
- [ ] `wordcount -l file.txt` prints only the line count
- [ ] `wordcount -c file.txt` prints only the character count
- [ ] `wordcount file1.txt file2.txt` prints per-file counts plus a total row
- [ ] `echo "hello world" | wordcount` reads from stdin and prints counts
- [ ] `wordcount --format table file.txt` outputs an aligned table
- [ ] `wordcount --version` prints version string
- [ ] `wordcount nonexistent.txt` prints error to stderr, exits non-zero
- [ ] All tests pass (`pytest`), minimum 80% coverage
- [ ] Installable via `pip install -e .` with `wordcount` entry point

## Team Composition
**Mandatory:**
- Project Lead: `project-lead` (resurrect candidate)
- QA Agent: `qa-engineer` (resurrect candidate)
- Scribe Agent: `scribe` (resurrect candidate)
- Git Commit Agent: `git-commit-agent` (resurrect candidate)

**Specialists:**
- Python CLI Developer: `python-cli-dev` (resurrect candidate) — implements the CLI tool

## Risk Register
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Empty file input returns "0 0 0" instead of error | Medium | Low | Explicit test case for empty files |
| Large file causes memory spike | Low | Medium | Stream line-by-line, don't read() entire file |
| Agent exits without RESPONSE file | Medium | Medium | Completion Guard + Stop Hook active |
| Watcher fails to auto-dispatch | Low | Medium | Caine monitors watcher notifications, can dispatch manually |

## Similar Past Projects (from Obsidian Brain)
- PROJ-2026-0205-mdstrip — Python CLI, src-layout, similar complexity. Key learning: always use src-layout.
- PROJ-2026-0209-jsonlint — Python CLI, first Phase B test. 0 infra fixes needed. Full resurrection staffing.

## Timeline
- Estimated duration: Single session
- Key milestones: Dev complete → QA pass → Commit → Done

## Required Skills
- Python CLI development (argparse, stdin handling)
- Python packaging (src-layout, pyproject.toml)
- pytest

---
**Human Operator Approval**: [x] Approved
**Notes**: E2E Test #7 — validating Completion Guard, Stop Hook, Rework Guard, Structured Completion Checklist
