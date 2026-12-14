# AGENTS.md — Project Rules for AI Coding Agents

> **Repository:** SecureNote CLI (`Task_19_Project_Rules_File`)
> **Purpose:** Authoritative engineering rules, conventions, security constraints, and workflow instructions for AI coding agents and contributors working in this repository.

---

## 1. Project Overview

**SecureNote CLI** is a beginner-friendly, local command-line note and snippet manager built with Python and SQLite. It allows users to create, list, view, search, update, delete, and safely export notes to Markdown or JSON files.

This repository exists both as a functional application and as a demonstration of how explicit project rules (`AGENTS.md`) shape AI-generated code quality, error handling, and security.

---

## 2. Technology Stack

| Layer | Technology | Version / Notes |
| --- | --- | --- |
| Language | Python | `3.11+` (developed and verified on Python `3.14.3`) |
| Database | SQLite | Python standard library `sqlite3` (zero external DB server) |
| CLI Framework | `argparse` | Python standard library |
| Testing | `pytest` | `9.2.0` |
| Linting & Formatting | `ruff` | `0.17.7` (rules: `E`, `F`, `I`, `N`, `UP`, `B`, `S`) |
| Packaging / Config | `pyproject.toml`, `requirements.txt` | Standard Python project metadata |

**Dependency Policy:** The runtime application (`src/secure_note/`) MUST use the Python standard library only. Do not introduce third-party runtime packages without explicit approval.

---

## 3. Setup, Installation, and Execution Commands

Run all commands from the project root (`Task_19_Project_Rules_File/`).

### 3.1 Environment Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3.2 Environment Setup (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3.3 Running the Application

Use `PYTHONPATH=src` (or run via the installed/configured environment):

```powershell
$env:PYTHONPATH = "src"
python -m secure_note --help
python -m secure_note add --title "Sprint Notes" --content "Review security rules" --tags work,security
python -m secure_note list
python -m secure_note view 1
python -m secure_note search "security"
python -m secure_note export 1 --filename sprint_notes.md --format md
```

### 3.4 Testing and Linting Commands

```powershell
# Run full test suite
.\.venv\Scripts\pytest.exe

# Run linter checks
.\.venv\Scripts\ruff.exe check src tests

# Check formatting
.\.venv\Scripts\ruff.exe format --check src tests
```

---

## 4. Project Architecture and File Organization

```text
Task_19_Project_Rules_File/
├── AGENTS.md                        # AI coding agent instructions (this file)
├── README.md                        # Project overview and reviewer guide
├── pyproject.toml                   # Pytest and Ruff configuration
├── requirements.txt                 # Development dependencies
├── .gitignore                       # Excluded artifacts, DB files, secrets
├── src/
│   └── secure_note/
│       ├── __init__.py              # Package version and public API exports
│       ├── __main__.py              # Module entry point (`python -m secure_note`)
│       ├── cli.py                   # Argument parsing and CLI output/exit codes
│       ├── exceptions.py            # Custom domain exception hierarchy
│       ├── exporter.py              # Safe Markdown and JSON file export logic
│       ├── models.py                # Immutable data models and field limits
│       ├── storage.py               # SQLite repository using parameterized SQL
│       └── validators.py            # Input validation and safe path resolution
├── tests/
│   ├── conftest.py                  # Shared pytest fixtures (temp DB, export dir)
│   ├── test_cli.py                  # End-to-end CLI command and error tests
│   ├── test_exporter.py             # Export formatting and path traversal tests
│   ├── test_storage.py              # CRUD, search, and SQL injection tests
│   └── test_validators.py           # Boundary and input validation unit tests
├── examples/
│   ├── before/                      # Unconstrained AI output examples (anti-patterns)
│   └── after/                       # Rule-compliant output examples
└── docs/
    ├── project_rules_explanation.md # Rationale for each rule category
    ├── before_after_comparison.md   # Detailed before-and-after code analysis
    └── linkedin_post.md             # Task 19 LinkedIn post draft
```

### Architectural Boundaries

- **`models.py`**: Pure data structures and domain constants. No I/O or database calls.
- **`validators.py`**: Pure validation and path sanitization functions. Must raise `ValidationError` or `SecurityError`.
- **`storage.py`**: Database access only. No `print()`, no `input()`, no CLI formatting.
- **`exporter.py`**: File export logic only. Must delegate path checking to `validators.resolve_safe_export_path`.
- **`cli.py`**: Argument parsing, calling domain/storage/exporter layers, formatting output, and mapping `SecureNoteError` subclasses to clean error messages and exit code `1`.

---

## 5. Coding Standards and Naming Conventions

1. **PEP 8 & Formatting:** Follow PEP 8 with an 88-character max line length (enforced by `ruff`). Use 4 spaces for indentation; never use tabs.
2. **Naming Conventions:**
   - Modules and packages: `lower_snake_case` (e.g., `validators.py`, `secure_note`).
   - Functions, methods, and variables: `lower_snake_case` (e.g., `create_note`, `note_id`).
   - Classes and exceptions: `PascalCase` (e.g., `NoteRepository`, `ValidationError`).
   - Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_TITLE_LENGTH`, `DEFAULT_DB_PATH`).
   - Private internal helpers: leading underscore (e.g., `_connect`, `_row_to_note`).
3. **Type Annotations:** Every function, method, and dataclass field MUST include explicit Python type hints (e.g., `def get_note(self, note_id: int) -> Note:`).
4. **Single Responsibility:** Keep functions focused and under ~40 lines where practical. Prefer early returns over deeply nested `if` blocks.
5. **Path Handling:** Always use `pathlib.Path` instead of raw string concatenation or `os.path.join` for filesystem paths.
6. **Immutability:** Use `@dataclass(frozen=True)` for value objects like `Note`.
7. **Imports:** Group imports in standard Ruff/isort order: (1) standard library, (2) third-party, (3) local application modules.

---

## 6. Error Handling Practices

1. **Custom Domain Exceptions:** All application errors MUST inherit from `SecureNoteError` defined in `src/secure_note/exceptions.py`:
   - `ValidationError`: Invalid user inputs (empty title, over-limit content, bad tag format, invalid ID).
   - `NotFoundError`: Requested note ID does not exist.
   - `StorageError`: Wrapped `sqlite3.Error` or `OSError` failures during persistence/export.
   - `SecurityError`: Blocked unsafe paths or disallowed file extensions.
2. **No Silent Failures:** Never swallow exceptions with bare `except:` or `except Exception: pass`. Always catch specific exceptions and either re-raise a domain exception with `raise ... from exc` or handle it explicitly.
3. **Validate at Boundaries:** Validate all user inputs in `validators.py` before any database write or file operation occurs.
4. **Context Managers:** Always open database connections and files using `with` statements (or explicit `try/finally` close guarantees) to prevent resource leaks.
5. **User-Facing CLI Errors:** Catch `SecureNoteError` in `cli.py`, print a concise, helpful message to `sys.stderr` (prefixed with `Error: `), and return exit code `1`. Never expose raw Python tracebacks for expected validation or not-found errors.

---

## 7. Security Guidelines

1. **Parameterized SQL Only:** Every SQLite query MUST use parameterized placeholders (`?`). String interpolation (`f"..."`, `%`, or `.format()`) in SQL statements is strictly forbidden.
2. **Path Traversal Prevention:** Before writing any export file, resolve both the export base directory and target path using `Path.resolve()`, strip/reject directory separators and `..` components in filenames, reject null bytes (`\x00`), enforce allowed extensions (`.md`, `.json`), and verify `target_path.is_relative_to(base_dir)`.
3. **No Dangerous Execution:** Never use `eval()`, `exec()`, `pickle.loads()`, `yaml.load()`, or `subprocess.run(..., shell=True)`.
4. **No Hardcoded Secrets:** Never store API keys, passwords, tokens, or personal credentials in source code, tests, or documentation.
5. **Least Privilege & Safe Defaults:** Store runtime databases and exports in explicit user/local paths ignored by Git (`.gitignore`), never in `src/` or `tests/`.

---

## 8. Testing Requirements

1. **Framework:** All tests MUST use `pytest` and live under `tests/` with filenames matching `test_*.py`.
2. **Isolation:** Tests MUST use temporary directories (`tmp_path` fixture) and isolated temporary SQLite databases. Never write test data to the user's real database or working directory.
3. **Required Coverage Areas:** Every new feature or bug fix MUST include tests covering:
   - Happy-path behavior.
   - Boundary and invalid input cases (`ValidationError`, `NotFoundError`).
   - Security edge cases (SQL injection payloads, path traversal attempts like `../../secret.md`).
4. **Verification Before Reporting:** Never mark a task complete without running `pytest` and `ruff check` and confirming zero failures.

---

## 9. Documentation Standards

1. **Docstrings:** Every public module, class, and function MUST have a clear Google-style docstring summarizing purpose, `Args:`, `Returns:`, and `Raises:` where applicable.
2. **Comments:** Explain *why* a non-obvious check or constraint exists (especially security checks), not *what* obvious syntax does.
3. **README & Docs Sync:** When CLI flags, commands, or project structure change, update `README.md` and `AGENTS.md` in the same change set.

---

## 10. Git Commit Guidelines

Follow Conventional Commits (`<type>: <short imperative summary>`):

- `feat:` — New user-facing feature or command
- `fix:` — Bug fix
- `docs:` — Documentation or `AGENTS.md` updates
- `test:` — Adding or updating tests
- `refactor:` — Code restructuring without behavior change
- `chore:` — Tooling, `.gitignore`, or dependency updates

Keep commits small, logical, and free of generated caches (`.venv/`, `__pycache__/`, `*.db`).

---

## 11. Rules Before Modifying Existing Code

Before editing any existing file in this repository, the AI agent MUST:

1. **Read the Target and Related Files:** Read the full module being modified, its imports, and its corresponding test file in `tests/`.
2. **Check Architectural Fit:** Verify the change belongs in that layer (e.g., do not put SQL inside `cli.py` or validation inside `models.py`).
3. **Preserve Existing Contracts:** Check all callers before altering a function signature, return type, or exception type.
4. **Plan Test Updates:** Identify which existing tests verify the area and what new unit/security tests must be added.
5. **Run Existing Baseline:** Run `pytest` before large refactors so regressions are immediately distinguishable from pre-existing behavior.

---

## 12. Prohibited Actions (Things the AI Agent Must NEVER Do)

The AI agent MUST **NEVER**:

1. Build SQL queries using f-strings, `%` formatting, string concatenation, or `.format()`.
2. Write files using unvalidated user-supplied paths or skip `resolve_safe_export_path()`.
3. Use bare `except:` blocks or silently ignore exceptions with `pass`.
4. Commit `.env` files, secrets, API keys, passwords, `*.db` files, or `.venv/` directories.
5. Use `eval()`, `exec()`, `pickle`, or `subprocess` with `shell=True`.
6. Introduce unapproved third-party runtime dependencies into `src/secure_note/`.
7. Mix business/SQL logic directly into CLI presentation code (`cli.py`).
8. Delete, weaken, or skip failing tests to make a test suite pass.
9. Fabricate command outputs, test results, file paths, or repository URLs.
10. Modify files outside the `Task_19_Project_Rules_File/` project directory.
