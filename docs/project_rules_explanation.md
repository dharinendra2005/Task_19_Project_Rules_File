# Project Rules Explanation (`AGENTS.md`)

This document explains why each section of [AGENTS.md](../AGENTS.md) exists in the **SecureNote CLI** repository and how it guides AI coding agents and human contributors toward consistent, maintainable, and secure engineering decisions.

---

## 1. Why AI Coding Agents Need a Project Rules File

Without repository-level instructions, an AI coding agent guesses conventions from general training patterns. Across multiple prompts or files, this causes:

- Inconsistent naming (`AddNote` vs `create_note`, mixed dictionary keys vs typed models).
- Unplanned dependencies or architectural drift (SQL queries inside CLI handlers).
- Weak error handling (bare `except:` blocks or missing boundary validation).
- Security regressions (f-string SQL interpolation, unsanitized file paths).

`AGENTS.md` eliminates ambiguity by acting as a single, version-controlled engineering contract read before any code is generated or modified.

---

## 2. Breakdown of Rule Categories

### Technology Stack & Dependency Policy (Section 2)
- Pins the project to Python `3.11+` (verified on `3.14.3`), `sqlite3`, `argparse`, `pytest`, and `ruff`.
- Prohibits unapproved third-party runtime packages in `src/secure_note/`, ensuring zero supply-chain bloat and trivial local setup.

### Setup, Execution, and Quality Commands (Section 3)
- Provides exact, tested commands for environment creation, CLI execution, `pytest`, and `ruff`.
- Prevents agents from inventing non-existent scripts or skipping lint/test verification.

### Architecture & File Organization (Section 4)
- Enforces clean separation of concerns:
  - `models.py`: immutable domain models and constants.
  - `validators.py`: input validation and path sanitization.
  - `storage.py`: SQLite persistence only.
  - `exporter.py`: Markdown and JSON export only.
  - `cli.py`: argument parsing, user output, and exit codes.
- Keeps business logic testable without running subprocesses.

### Coding Standards & Naming Conventions (Section 5)
- Mandates PEP 8, 88-char max line length, `lower_snake_case` functions/variables, `PascalCase` classes/exceptions, `UPPER_SNAKE_CASE` constants, full type annotations, `@dataclass(frozen=True)` models, and `pathlib.Path`.

### Error Handling Practices (Section 6)
- Standardizes failures through the `SecureNoteError` hierarchy (`ValidationError`, `NotFoundError`, `StorageError`, `SecurityError`).
- Bans bare `except:` and silent swallowing of exceptions.
- Requires context-managed resource cleanup and clean `stderr` messages (exit code `1`) in `cli.py`.

### Security Guidelines (Section 7)
- Mandates parameterized SQL (`?` placeholders) and escaped `LIKE` wildcards.
- Mandates `resolve_safe_export_path()` with `Path.resolve()` + `is_relative_to()` to prevent directory traversal (`../`).
- Bans `eval()`, `exec()`, `pickle`, `shell=True`, and hardcoded secrets.

### Testing & Pre-Modification Rules (Sections 8 & 11)
- Requires `pytest` tests in `tests/` using `tmp_path` isolation covering happy paths, boundary validation, and security attack payloads.
- Requires agents to read target files, callers, and tests before modifying existing code.

### Prohibited Actions — Things Never To Do (Section 12)
- Provides an explicit negative-constraint checklist so unsafe patterns are blocked immediately during code generation and review.
