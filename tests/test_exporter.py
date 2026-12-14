"""Tests for safe Markdown and JSON note export."""

import json
from pathlib import Path

import pytest

from secure_note.exceptions import SecurityError, ValidationError
from secure_note.exporter import export_note_to_markdown, export_notes_to_json
from secure_note.storage import NoteRepository


def test_export_note_to_markdown_creates_valid_file(
    repo: NoteRepository,
    export_dir: Path,
) -> None:
    """Markdown export writes expected headings and metadata inside export_dir."""
    note = repo.create_note("Security Audit", "All checks green.", tags=["sec"])
    out_path = export_note_to_markdown(note, export_dir, "audit.md")

    assert out_path.parent == export_dir.resolve()
    text = out_path.read_text(encoding="utf-8")
    assert "# Security Audit" in text
    assert "- **Tags:** sec" in text
    assert "All checks green." in text


def test_export_notes_to_json_serializes_list(
    repo: NoteRepository,
    export_dir: Path,
) -> None:
    """JSON export writes valid JSON array of note dictionaries."""
    n1 = repo.create_note("Alpha", "First note")
    n2 = repo.create_note("Beta", "Second note")
    out_path = export_notes_to_json([n1, n2], export_dir, "backup.json")

    parsed = json.loads(out_path.read_text(encoding="utf-8"))
    assert len(parsed) == 2
    assert parsed[0]["title"] == "Alpha"
    assert parsed[1]["title"] == "Beta"


def test_export_blocks_path_traversal_and_wrong_extension(
    repo: NoteRepository,
    export_dir: Path,
) -> None:
    """Exporting outside export_dir or with mismatched extension is rejected."""
    note = repo.create_note("Test", "Body")
    with pytest.raises(SecurityError):
        export_note_to_markdown(note, export_dir, "../escape.md")
    with pytest.raises(ValidationError):
        export_note_to_markdown(note, export_dir, "wrong.json")
