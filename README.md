# SecureNote CLI — AI Coding Agent Project Rules (`AGENTS.md`)

**Internship Task 19: Project Rules File**

---

## 1. Project Overview

**SecureNote CLI** is a lightweight, beginner-friendly local note and snippet manager written in Python with SQLite storage and safe Markdown/JSON export. Alongside the working CLI application, this repository implements a comprehensive **`AGENTS.md`** project rules file and demonstrates—with runnable code, automated tests, and linter evidence—how explicit engineering rules transform AI coding agent output.

---

## 2. Task Objective

The objective of Internship Task 19 is to design and validate a professional AI coding agent rules file ([AGENTS.md](AGENTS.md)) that defines:

- Technology stack and zero-bloat dependency boundaries.
- Setup, installation, execution, and testing commands.
- Clean architecture, naming conventions, and PEP 8 coding standards.
- Validation, custom exceptions, and error-handling rules.
- Security guidelines (parameterized SQL, path traversal defense, no unsafe execution).
- Pre-modification checklist and prohibited actions (*Things Never To Do*).
- Concrete before-and-after comparisons proving how rules change generated code.

---

## 3. Technologies Used

| Component | Technology | Notes |
| --- | --- | --- |
| Language | Python `3.11+` | Verified on Python `3.14.3` |
| Persistence | `sqlite3` (stdlib) | Local SQLite database with parameterized queries |
| CLI | `argparse` (stdlib) | Clean subcommands and exit codes |
| Testing | `pytest` `9.2.0` | Isolated unit, integration, and security tests |
| Linting & Formatting | `ruff` `0.17.7` | Enforces `E`, `F`, `I`, `N`, `UP`, `B`, `S` rules |
| Version Control | Git | Conventional Commits + `.gitignore` |

---

## 4. Folder Structure

```text
Task_19_Project_Rules_File/
├── AGENTS.md                        # Authoritative AI coding agent rules file
├── README.md                        # Project overview and reviewer guide
├── pyproject.toml                   # Pytest and Ruff configuration
├── requirements.txt                 # Development dependencies (pytest, ruff)
├── .gitignore                       # Ignores .venv, caches, DB files, secrets
├── src/
│   └── secure_note/
│       ├── __init__.py              # Package metadata and public exports
│       ├── __main__.py              # Entry point for `python -m secure_note`
│       ├── cli.py                   # CLI parser, command dispatch, stderr handling
│       ├── exceptions.py            # Custom domain exception hierarchy
│       ├── exporter.py              # Safe Markdown and JSON exporters
│       ├── models.py                # Frozen Note dataclass and validation limits
│       ├── storage.py               # Parameterized SQLite NoteRepository
│       └── validators.py            # Input validation & path traversal guard
├── tests/
│   ├── conftest.py                  # Isolated temporary DB and export fixtures
│   ├── test_cli.py                  # End-to-end CLI and exit-code tests
│   ├── test_exporter.py             # Export output and traversal security tests
│   ├── test_storage.py              # CRUD, search, and SQL injection tests
│   └── test_validators.py           # Boundary and filename validation tests
├── examples/
│   ├── before/                      # Anti-pattern examples without rules
│   │   ├── 01_coding_style_before.py
│   │   ├── 02_error_handling_before.py
│   │   └── 03_security_before.py
│   └── after/                       # Rule-compliant implementations
│       ├── 01_coding_style_after.py
│       ├── 02_error_handling_after.py
│       └── 03_security_after.py
└── docs/
    ├── project_rules_explanation.md # Why each rule section matters
    ├── before_after_comparison.md   # Detailed before/after code analysis
    └── linkedin_post.md             # Internship Task 19 LinkedIn draft
```

---

## 5. Features

- **Full Note Lifecycle:** Create (`add`), list (`list` with `--tag` filter), inspect (`view`), search (`search`), update (`update`), and delete (`delete`) notes from the command line.
- **Safe Export:** Export individual notes to Markdown (`.md`) or collections to JSON (`.json`) inside a confined export directory.
- **Strict Input Validation:** Rejects blank titles/content, oversized fields, invalid tags, and non-positive IDs with clear `ValidationError` messages.
- **Built-In Security Controls:**
  - Parameterized SQL queries (`?` placeholders) and escaped `LIKE` wildcards prevent SQL injection.
  - `resolve_safe_export_path()` blocks `../`, path separators, null bytes, and disallowed file extensions.
- **Clean Error Reporting:** Domain errors print concise `Error: ...` messages to `stderr` and exit with code `1` (no raw tracebacks).

---

## 6. Project Rules Explanation

[AGENTS.md](AGENTS.md) acts as the engineering contract for any AI coding agent working in this repository. It removes guesswork across 12 structured sections:

1. **Overview & Tech Stack:** Prevents unapproved third-party dependencies.
2. **Setup & Commands:** Standardizes virtual environment, CLI, `pytest`, and `ruff` commands.
3. **Architecture:** Enforces strict separation between models, validators, SQLite storage, exporters, and CLI presentation.
4. **Coding Standards:** Mandates PEP 8, type annotations, frozen dataclasses, `pathlib.Path`, and Google-style docstrings.
5. **Error Handling:** Requires typed domain exceptions (`SecureNoteError` hierarchy) and prohibits bare `except:`.
6. **Security Rules:** Mandates parameterized SQL, path-traversal checks, and bans `eval()`, `exec()`, `pickle`, `shell=True`, and hardcoded secrets.
7. **Pre-Modification & Prohibited Rules:** Requires reading target files/tests before editing and explicitly lists 10 *Things Never To Do*.

See [docs/project_rules_explanation.md](docs/project_rules_explanation.md) for the complete rationale.

---

## 7. Installation Steps

Clone or open the repository and create a virtual environment from the project root:

**Windows PowerShell:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## 8. Execution Commands

Run commands from the project root with `PYTHONPATH=src`:

**Windows PowerShell:**
```powershell
$env:PYTHONPATH = "src"

# View CLI help
python -m secure_note --help

# Create a note
python -m secure_note add --title "Project Rules" --content "Always parameterize SQL." --tags security,python

# List all notes (or filter by tag)
python -m secure_note list
python -m secure_note list --tag security

# View a specific note
python -m secure_note view 1

# Search notes safely
python -m secure_note search "parameterize"

# Update a note
python -m secure_note update 1 --title "Project Rules v2"

# Export a note to Markdown or JSON
python -m secure_note export 1 --filename project_rules.md --format md
python -m secure_note export --filename all_notes.json --format json

# Delete a note
python -m secure_note delete 1
```

*(On macOS/Linux, replace `$env:PYTHONPATH = "src"` with `export PYTHONPATH=src`.)*

---

## 9. Testing and Linting Instructions

Run the automated test suite and static checks:

```powershell
# Run all 33 pytest unit, integration, and security tests
.\.venv\Scripts\pytest.exe

# Run Ruff linter (including flake8-bandit security checks)
.\.venv\Scripts\ruff.exe check src tests examples/after

# Verify code formatting
.\.venv\Scripts\ruff.exe format --check src tests examples/after
```

---

## 10. Before-and-After Comparison Summary

| Area | Without `AGENTS.md` (`examples/before/`) | With `AGENTS.md` (`examples/after/` & `src/`) |
| --- | --- | --- |
| **Coding Style** | `AddNote(T, c, tgs=[])`, 2-space indent, mutable default bug, untyped dicts | `Note` frozen dataclass, `lower_snake_case`, type hints, Google docstrings |
| **Error Handling** | Bare `except:` returning `None`, leaked connections, no input checks | `ValidationError`/`NotFoundError`/`StorageError`, managed connections, clean CLI exit `1` |
| **Security** | f-string SQL (`S608`), `os.path.join` allowing `../../` traversal | Parameterized `?` SQL + escaped `LIKE`, `Path.resolve().is_relative_to()` guard |
| **Ruff Verification** | **12 lint & security errors** | **0 errors** across `src/`, `tests/`, and `examples/after/` |

Read the full analysis with line-by-line code evidence in [docs/before_after_comparison.md](docs/before_after_comparison.md).

---

## 11. Screenshots / Reviewer Verification Evidence Instructions

To capture verification evidence or screenshots for internship review:

1. Run `.\.venv\Scripts\pytest.exe` and capture the `33 passed` terminal output.
2. Run `.\.venv\Scripts\ruff.exe check examples/before` and `.\.venv\Scripts\ruff.exe check src tests examples/after` side by side to show the drop from 12 errors to 0 errors.
3. Run a live CLI session (`add`, `list`, `search "' OR '1'='1"`, and `export 1 --filename ../escape.md`) to observe normal CRUD output alongside blocked SQL injection and path-traversal attempts.

---

## 12. Key Learnings

- **Rules prevent subtle bugs early:** Clear architectural and style rules eliminate mutable default arguments, inconsistent naming, and leaky abstractions before code is written.
- **Security rules must be explicit and testable:** Requiring parameterized SQL and `Path.is_relative_to()` verification turns abstract security advice into unit-tested guarantees.
- **Negative constraints matter:** A dedicated *Things Never To Do* section stops AI agents from taking shortcuts like bare `except:` blocks or raw string SQL.

---

## 13. Conclusion

Task 19 demonstrates that a well-structured `AGENTS.md` file acts as an executable engineering standard. Paired with `pytest` and `ruff`, project rules make AI-assisted development predictable, maintainable, and secure from the first commit.
