"""SQLite persistence layer for SecureNote CLI."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from secure_note.exceptions import NotFoundError, StorageError, ValidationError
from secure_note.models import Note
from secure_note.validators import (
    validate_content,
    validate_note_id,
    validate_search_query,
    validate_tags,
    validate_title,
)

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    tags_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def _utc_now_iso() -> str:
    """Return the current UTC timestamp formatted as ISO-8601."""
    return datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _escape_like_term(term: str) -> str:
    """Escape SQL LIKE wildcard characters so user search input is treated literally."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class NoteRepository:
    """Repository managing Note CRUD operations in a local SQLite database."""

    def __init__(self, db_path: Path) -> None:
        """Initialize the repository and ensure database schema exists.

        Args:
            db_path: Filesystem path to the SQLite database file.

        Raises:
            StorageError: If the parent directory or database cannot be initialized.
        """
        self._db_path = db_path
        try:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as conn:
                conn.execute(_SCHEMA_SQL)
        except (OSError, sqlite3.Error) as exc:
            raise StorageError(f"Failed to initialize database: {exc}") from exc

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Open a managed SQLite connection that commits and always closes."""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        finally:
            # Always close connections explicitly to avoid file locks on Windows.
            conn.close()

    @staticmethod
    def _row_to_note(row: sqlite3.Row) -> Note:
        """Convert a database row into an immutable Note instance."""
        raw_tags = json.loads(row["tags_json"])
        return Note(
            id=int(row["id"]),
            title=str(row["title"]),
            content=str(row["content"]),
            tags=tuple(str(tag) for tag in raw_tags),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    def create_note(
        self,
        title: str,
        content: str,
        tags: list[str] | tuple[str, ...] | None = None,
    ) -> Note:
        """Validate and persist a new note.

        Args:
            title: Note title.
            content: Note body text.
            tags: Optional sequence of tags.

        Returns:
            Newly created Note with assigned database ID.

        Raises:
            ValidationError: If any field fails validation.
            StorageError: If database insertion fails.
        """
        clean_title = validate_title(title)
        clean_content = validate_content(content)
        clean_tags = validate_tags(tags)
        now = _utc_now_iso()

        try:
            with self._connect() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO notes (
                        title, content, tags_json, created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        clean_title,
                        clean_content,
                        json.dumps(list(clean_tags)),
                        now,
                        now,
                    ),
                )
                note_id = int(cursor.lastrowid)
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to create note: {exc}") from exc

        return Note(
            id=note_id,
            title=clean_title,
            content=clean_content,
            tags=clean_tags,
            created_at=now,
            updated_at=now,
        )

    def get_note(self, note_id: int) -> Note:
        """Retrieve a single note by its ID.

        Args:
            note_id: Positive integer ID of the note.

        Returns:
            Matching Note instance.

        Raises:
            ValidationError: If note_id is invalid.
            NotFoundError: If no note matches note_id.
            StorageError: If database query fails.
        """
        valid_id = validate_note_id(note_id)
        try:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT id, title, content, tags_json, created_at, updated_at
                    FROM notes
                    WHERE id = ?
                    """,
                    (valid_id,),
                ).fetchone()
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to fetch note {valid_id}: {exc}") from exc

        if row is None:
            raise NotFoundError(f"Note with ID {valid_id} was not found.")
        return self._row_to_note(row)

    def list_notes(self, tag: str | None = None) -> list[Note]:
        """List all notes ordered from newest to oldest, optionally filtered by tag.

        Args:
            tag: Optional tag filter.

        Returns:
            List of matching Note instances.

        Raises:
            ValidationError: If tag filter is invalid.
            StorageError: If database query fails.
        """
        normalized_filter: str | None = None
        if tag is not None:
            validated = validate_tags([tag])
            if validated:
                normalized_filter = validated[0]

        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT id, title, content, tags_json, created_at, updated_at
                    FROM notes
                    ORDER BY id DESC
                    """
                ).fetchall()
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to list notes: {exc}") from exc

        notes = [self._row_to_note(row) for row in rows]
        if normalized_filter is not None:
            return [note for note in notes if normalized_filter in note.tags]
        return notes

    def search_notes(self, query: str) -> list[Note]:
        """Search notes where title, content, or tags match the query substring.

        Uses parameterized SQL queries with escaped LIKE wildcards to prevent
        SQL injection and unintended wildcard expansion.

        Args:
            query: Search term string.

        Returns:
            List of matching Note instances ordered newest first.

        Raises:
            ValidationError: If query is empty or exceeds max length.
            StorageError: If database query fails.
        """
        clean_query = validate_search_query(query)
        like_pattern = f"%{_escape_like_term(clean_query)}%"

        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT id, title, content, tags_json, created_at, updated_at
                    FROM notes
                    WHERE title LIKE ? ESCAPE '\\'
                       OR content LIKE ? ESCAPE '\\'
                       OR tags_json LIKE ? ESCAPE '\\'
                    ORDER BY id DESC
                    """,
                    (like_pattern, like_pattern, like_pattern),
                ).fetchall()
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to search notes: {exc}") from exc

        return [self._row_to_note(row) for row in rows]

    def update_note(
        self,
        note_id: int,
        *,
        title: str | None = None,
        content: str | None = None,
        tags: list[str] | tuple[str, ...] | None = None,
    ) -> Note:
        """Update selected fields of an existing note.

        Args:
            note_id: ID of the note to update.
            title: Optional new title.
            content: Optional new content.
            tags: Optional replacement tags sequence.

        Returns:
            Updated Note instance.

        Raises:
            ValidationError: If no fields are provided or validation fails.
            NotFoundError: If note_id does not exist.
            StorageError: If database update fails.
        """
        if title is None and content is None and tags is None:
            raise ValidationError("Provide at least one field to update.")

        existing = self.get_note(note_id)
        new_title = validate_title(title) if title is not None else existing.title
        new_content = (
            validate_content(content) if content is not None else existing.content
        )
        new_tags = validate_tags(tags) if tags is not None else existing.tags
        now = _utc_now_iso()

        try:
            with self._connect() as conn:
                conn.execute(
                    """
                    UPDATE notes
                    SET title = ?, content = ?, tags_json = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        new_title,
                        new_content,
                        json.dumps(list(new_tags)),
                        now,
                        existing.id,
                    ),
                )
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to update note {existing.id}: {exc}") from exc

        return Note(
            id=existing.id,
            title=new_title,
            content=new_content,
            tags=new_tags,
            created_at=existing.created_at,
            updated_at=now,
        )

    def delete_note(self, note_id: int) -> None:
        """Delete a note by its ID.

        Args:
            note_id: Positive integer ID of the note to remove.

        Raises:
            ValidationError: If note_id is invalid.
            NotFoundError: If no note exists for note_id.
            StorageError: If database deletion fails.
        """
        valid_id = validate_note_id(note_id)
        try:
            with self._connect() as conn:
                cursor = conn.execute(
                    "DELETE FROM notes WHERE id = ?",
                    (valid_id,),
                )
                deleted_count = cursor.rowcount
        except sqlite3.Error as exc:
            raise StorageError(f"Failed to delete note {valid_id}: {exc}") from exc

        if deleted_count == 0:
            raise NotFoundError(f"Note with ID {valid_id} was not found.")
