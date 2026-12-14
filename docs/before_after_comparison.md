# Before-and-After Comparison: How `AGENTS.md` Changes AI Agent Output

This document provides concrete, verifiable evidence of how the rules in [AGENTS.md](../AGENTS.md) transform AI-generated code from ad-hoc prototypes into production-grade, tested software.

---

## Automated Verification Evidence (`ruff`)

Running `ruff check` against the unconstrained `examples/before/` files versus the rule-compliant `examples/after/` files and `src/secure_note/` produces:

- `examples/before/`: **12 lint and security errors** (`S608` SQL injection, `E722` bare `except`, `B006` mutable default argument, `N802`/`N803`/`N806` naming violations, `E401`, `I001`, `E501`).
- `examples/after/` & `src/secure_note/` & `tests/`: **0 errors**, **100% formatted**, and **33/33 `pytest` tests passing**.

---

## Example 1: Coding Style, Naming Conventions, and Architecture

### Original Output (`examples/before/01_coding_style_before.py`)

```python
import sqlite3, json

def AddNote(T, c, tgs = []):
  db = sqlite3.connect("notes.db")
  cur = db.cursor()
  cur.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, title TEXT, content TEXT, tags TEXT)")
  x = json.dumps(tgs)
  cur.execute("INSERT INTO notes(title,content,tags) VALUES (?,?,?)", (T, c, x))
  db.commit()
  ID = cur.lastrowid
  db.close()
  return {"id": ID, "Title": T, "content": c, "TAGS": tgs}
```

### Problem in the Original Output

1. **Inconsistent naming & style:** Uses `PascalCase` for a function (`AddNote`), single-letter/uppercase variables (`T`, `c`, `x`, `ID`), 2-space indentation, multiple imports on one line, and inconsistent dictionary keys (`"Title"`, `"TAGS"`, `"content"`).
2. **Mutable default argument bug:** `tgs = []` shares one list across calls (`B006`).
3. **No type hints or docstrings:** Callers cannot infer parameter or return contracts statically.
4. **Mixed responsibilities:** Database schema creation, SQL insertion, and data representation are tangled together.

### Relevant Project Rules (`AGENTS.md`)

- **Section 4 (Architectural Boundaries):** Separate `models.py`, `storage.py`, and `cli.py`.
- **Section 5 (Coding Standards and Naming Conventions):** PEP 8 (4-space indent, 88-char max line), `lower_snake_case` functions/variables, `PascalCase` classes, full type hints, and `@dataclass(frozen=True)`.
- **Section 9 (Documentation Standards):** Google-style docstrings on all public modules, classes, and functions.

### Improved Output (`examples/after/01_coding_style_after.py` & `src/secure_note/models.py`)

```python
@dataclass(frozen=True)
class Note:
    """Immutable representation of a stored note.

    Attributes:
        id: Unique database identifier, or None before persistence.
        title: Validated non-empty note title.
        content: Validated note body text.
        tags: Normalized tuple of unique lowercase tags.
        created_at: UTC ISO-8601 creation timestamp.
        updated_at: UTC ISO-8601 last-update timestamp.
    """

    id: int | None
    title: str
    content: str
    tags: tuple[str, ...]
    created_at: str
    updated_at: str


def format_note_summary(note: Note) -> str:
    """Format a single-line summary for CLI list output.

    Args:
        note: Note instance to summarize.

    Returns:
        Human-readable summary line.
    """
    tags_display = ", ".join(note.tags) if note.tags else "-"
    return f"[{note.id}] {note.title} (tags: {tags_display}) [{note.updated_at}]"
```

### How the Rule Improved the Result

- Replaced ad-hoc dicts with an immutable, strongly typed `Note` dataclass.
- Eliminated the mutable default bug (`tuple[str, ...]` + `tags=None` default in `NoteRepository.create_note`).
- Achieved zero Ruff style/naming violations and clear IDE/static-analysis support.

---

## Example 2: Input Validation and Error Handling

### Original Output (`examples/before/02_error_handling_before.py`)

```python
import sqlite3

def get_and_update_note(note_id, new_title):
    try:
        conn = sqlite3.connect("notes.db")
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        conn.execute("UPDATE notes SET title = ? WHERE id = ?", (new_title, note_id))
        conn.commit()
        return row[1]  # Raises TypeError if row is None, swallowed below!
    except:
        return None
```

### Problem in the Original Output

1. **Missing input validation:** Accepts blank titles (`"   "`), oversized strings, or non-positive IDs (`-1`, `0`).
2. **Bare `except:` swallows all errors (`E722`):** Masks database failures, missing records (`TypeError` when `row is None`), and even keyboard interrupts, returning `None` with no diagnostic feedback.
3. **Resource leak:** The SQLite connection is never closed in a `finally` or context manager.

### Relevant Project Rules (`AGENTS.md`)

- **Section 6 (Error Handling Practices):** Use `SecureNoteError` subclasses (`ValidationError`, `NotFoundError`, `StorageError`), ban bare `except:`, validate at boundaries in `validators.py`, use context managers, and catch `SecureNoteError` cleanly in `cli.py` with exit code `1`.
- **Section 12 (Prohibited Actions #3):** Never use bare `except:` or silently ignore exceptions.

### Improved Output (`examples/after/02_error_handling_after.py` & `src/secure_note/validators.py`)

```python
def validate_title(title: str) -> str:
    """Validate and normalize a note title.

    Args:
        title: Raw title string supplied by the caller.

    Returns:
        Trimmed, non-empty title string.

    Raises:
        ValidationError: If title is blank or exceeds MAX_TITLE_LENGTH.
    """
    if not isinstance(title, str):
        raise ValidationError("Title must be a string.")
    cleaned = title.strip()
    if not cleaned:
        raise ValidationError("Title cannot be empty or whitespace.")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValidationError(
            f"Title exceeds maximum length of {MAX_TITLE_LENGTH} characters."
        )
    return cleaned


def run_safe_title_check(raw_title: str) -> int:
    """Validate a title and map domain errors to clean CLI exit codes."""
    try:
        valid = validate_title(raw_title)
    except SecureNoteError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Accepted title: {valid}")
    return 0
```

### How the Rule Improved the Result

- Invalid or missing inputs fail fast with explicit, actionable exceptions (`ValidationError`, `NotFoundError`).
- Database errors are wrapped as `StorageError` via `raise ... from exc` instead of being hidden.
- The CLI reports clean `Error: ...` messages to `stderr` with exit code `1` and zero leaked stack traces (verified by `tests/test_cli.py`).

---

## Example 3: Security (SQL Injection and Path Traversal Prevention)

### Original Output (`examples/before/03_security_before.py`)

```python
import os
import sqlite3

def search_notes_unsafe(user_query):
    conn = sqlite3.connect("notes.db")
    # VULNERABILITY 1 (SQL Injection): f-string interpolation allows arbitrary SQL!
    sql = f"SELECT id, title, content FROM notes WHERE title LIKE '%{user_query}%'"
    return conn.execute(sql).fetchall()

def export_note_unsafe(export_dir, user_filename, body):
    # VULNERABILITY 2 (Path Traversal): os.path.join lets '../../outside.md' escape!
    path = os.path.join(export_dir, user_filename)
    with open(path, "w") as f:
        f.write(body)
    return path
```

### Problem in the Original Output

1. **SQL Injection (`S608`):** Interpolating `user_query` directly into SQL allows crafted inputs such as `' OR '1'='1` to alter query logic or crash/abuse statements.
2. **Unescaped `LIKE` wildcards:** Searching for `%` or `_` matches unintended records instead of literal characters.
3. **Path Traversal (Arbitrary File Write):** `os.path.join(export_dir, "../../outside.md")` writes outside `export_dir`, and arbitrary extensions (`.py`, `.exe`) are permitted.

### Relevant Project Rules (`AGENTS.md`)

- **Section 7 (Security Guidelines #1 & #2):** Parameterized SQL (`?` placeholders) only; path traversal protection via `Path.resolve()`, separator/null-byte rejection, extension allowlist, and `is_relative_to()`.
- **Section 12 (Prohibited Actions #1 & #2):** Never build SQL strings with f-strings or write files using unvalidated paths.

### Improved Output (`examples/after/03_security_after.py` & `src/secure_note/validators.py` & `src/secure_note/storage.py`)

```python
def search_notes_safe(conn: sqlite3.Connection, user_query: str) -> list[sqlite3.Row]:
    """Search notes safely using parameterized SQL and escaped LIKE wildcards."""
    escaped = user_query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"
    return conn.execute(
        """
        SELECT id, title, content
        FROM notes
        WHERE title LIKE ? ESCAPE '\\'
        """,
        (pattern,),
    ).fetchall()


def export_note_safe(export_dir: Path, user_filename: str, body: str) -> Path:
    """Export note text only after verifying the path stays within export_dir."""
    safe_path = resolve_safe_export_path(
        export_dir,
        user_filename,
        allowed_extensions=(".md",),
    )
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    with safe_path.open("w", encoding="utf-8") as handle:
        handle.write(body)
    return safe_path
```

### How the Rule Improved the Result

- SQL injection payloads such as `"' OR '1'='1'; DROP TABLE notes; --"` are bound strictly as literal string parameters and return `[]` without touching schema or data (verified in `tests/test_storage.py::test_search_prevents_sql_injection_and_wildcard_abuse`).
- Traversal payloads such as `"../secret.md"`, `"..\\secret.md"`, `"nested/file.md"`, and `"file.md\x00.txt"` immediately raise `SecurityError` before any file handle is opened (verified in `tests/test_validators.py` and `tests/test_exporter.py`).
