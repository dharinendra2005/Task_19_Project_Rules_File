"""Example 1 (AFTER AGENTS.md): Rule-Compliant Style, Types, and Architecture.

Matches the coding standards implemented in `src/secure_note/models.py`
and `src/secure_note/storage.py`.
"""

from dataclasses import dataclass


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
