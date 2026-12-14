"""Example 3 (AFTER AGENTS.md): Parameterized SQL & Path Traversal Prevention.

Demonstrates the security rules enforced in `src/secure_note/storage.py`
and `src/secure_note/validators.py`.
"""

import sqlite3
from pathlib import Path

from secure_note.validators import resolve_safe_export_path


def search_notes_safe(conn: sqlite3.Connection, user_query: str) -> list[sqlite3.Row]:
    """Search notes safely using parameterized SQL and escaped LIKE wildcards.

    Args:
        conn: Open SQLite connection.
        user_query: Validated search term.

    Returns:
        Matching database rows.
    """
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
    """Export note text only after verifying the path stays within export_dir.

    Args:
        export_dir: Trusted output directory.
        user_filename: User-supplied filename (e.g. 'report.md').
        body: Markdown text to write.

    Returns:
        Resolved Path inside export_dir.
    """
    safe_path = resolve_safe_export_path(
        export_dir,
        user_filename,
        allowed_extensions=(".md",),
    )
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    with safe_path.open("w", encoding="utf-8") as handle:
        handle.write(body)
    return safe_path
