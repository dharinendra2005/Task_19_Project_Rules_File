"""Safe file export helpers for SecureNote CLI."""

import json
from dataclasses import asdict
from pathlib import Path

from secure_note.exceptions import StorageError
from secure_note.models import Note
from secure_note.validators import resolve_safe_export_path


def _write_text_safely(target_path: Path, body: str) -> Path:
    """Create parent directory if needed and write UTF-8 text to target_path."""
    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        with target_path.open("w", encoding="utf-8") as handle:
            handle.write(body)
    except OSError as exc:
        raise StorageError(f"Failed to write export file: {exc}") from exc
    return target_path


def export_note_to_markdown(note: Note, export_dir: Path, filename: str) -> Path:
    """Export a single note to a Markdown file inside export_dir.

    Args:
        note: Note instance to export.
        export_dir: Trusted directory where exported files are stored.
        filename: Output filename ending in '.md'.

    Returns:
        Resolved path of the created Markdown file.

    Raises:
        SecurityError: If filename attempts directory traversal.
        ValidationError: If filename is invalid or extension is not '.md'.
        StorageError: If writing the file fails.
    """
    target_path = resolve_safe_export_path(
        export_dir,
        filename,
        allowed_extensions=(".md",),
    )
    tags_line = ", ".join(note.tags) if note.tags else "none"
    markdown_body = (
        f"# {note.title}\n\n"
        f"- **ID:** {note.id}\n"
        f"- **Tags:** {tags_line}\n"
        f"- **Created:** {note.created_at}\n"
        f"- **Updated:** {note.updated_at}\n\n"
        f"{note.content}\n"
    )
    return _write_text_safely(target_path, markdown_body)


def export_notes_to_json(notes: list[Note], export_dir: Path, filename: str) -> Path:
    """Export one or more notes to a JSON file inside export_dir.

    Args:
        notes: Sequence of Note instances to serialize.
        export_dir: Trusted directory where exported files are stored.
        filename: Output filename ending in '.json'.

    Returns:
        Resolved path of the created JSON file.

    Raises:
        SecurityError: If filename attempts directory traversal.
        ValidationError: If filename is invalid or extension is not '.json'.
        StorageError: If writing the file fails.
    """
    target_path = resolve_safe_export_path(
        export_dir,
        filename,
        allowed_extensions=(".json",),
    )
    payload = [asdict(note) for note in notes]
    serialized = json.dumps(payload, indent=2) + "\n"
    return _write_text_safely(target_path, serialized)
