"""Unit tests for input validation and safe path resolution."""

from pathlib import Path

import pytest

from secure_note.exceptions import SecurityError, ValidationError
from secure_note.models import MAX_CONTENT_LENGTH, MAX_TAGS_COUNT, MAX_TITLE_LENGTH
from secure_note.validators import (
    resolve_safe_export_path,
    validate_content,
    validate_note_id,
    validate_search_query,
    validate_tags,
    validate_title,
)


def test_validate_title_trims_valid_input() -> None:
    """Whitespace around a valid title is trimmed."""
    assert validate_title("  Project Kickoff  ") == "Project Kickoff"


@pytest.mark.parametrize("bad_title", ["", "   ", "\n\t"])
def test_validate_title_rejects_blank(bad_title: str) -> None:
    """Blank or whitespace-only titles raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_title(bad_title)


def test_validate_title_rejects_over_limit() -> None:
    """Titles exceeding MAX_TITLE_LENGTH raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_title("a" * (MAX_TITLE_LENGTH + 1))


def test_validate_content_rejects_empty_and_oversized() -> None:
    """Blank or oversized note bodies raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_content("   ")
    with pytest.raises(ValidationError):
        validate_content("x" * (MAX_CONTENT_LENGTH + 1))


def test_validate_tags_normalizes_and_deduplicates() -> None:
    """Tags are lowercased, trimmed, and deduplicated in order."""
    result = validate_tags([" Work ", "security", "work", "Python-3"])
    assert result == ("work", "security", "python-3")


def test_validate_tags_rejects_invalid_characters_and_count() -> None:
    """Invalid characters or too many tags raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_tags(["bad tag!"])
    too_many = [f"tag{i}" for i in range(MAX_TAGS_COUNT + 1)]
    with pytest.raises(ValidationError):
        validate_tags(too_many)


@pytest.mark.parametrize("bad_id", [0, -1, True])
def test_validate_note_id_rejects_non_positive(bad_id: int) -> None:
    """Zero, negative, and boolean IDs raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_note_id(bad_id)


def test_validate_search_query_rejects_blank() -> None:
    """Empty search queries raise ValidationError."""
    with pytest.raises(ValidationError):
        validate_search_query("   ")


def test_resolve_safe_export_path_accepts_valid_filename(tmp_path: Path) -> None:
    """Valid filenames resolve strictly within the export base directory."""
    resolved = resolve_safe_export_path(tmp_path, "weekly_report.md")
    assert resolved == tmp_path.resolve() / "weekly_report.md"


@pytest.mark.parametrize(
    "malicious_name",
    [
        "../secret.md",
        "..\\secret.md",
        "nested/file.md",
        "nested\\file.md",
        "file.md\x00.txt",
        "..",
    ],
)
def test_resolve_safe_export_path_blocks_traversal(
    tmp_path: Path,
    malicious_name: str,
) -> None:
    """Directory traversal and path separator payloads raise SecurityError."""
    with pytest.raises(SecurityError):
        resolve_safe_export_path(tmp_path, malicious_name)


@pytest.mark.parametrize("bad_ext", ["notes.txt", "script.py", "no_extension"])
def test_resolve_safe_export_path_rejects_disallowed_extension(
    tmp_path: Path,
    bad_ext: str,
) -> None:
    """Unsupported file extensions raise ValidationError."""
    with pytest.raises(ValidationError):
        resolve_safe_export_path(tmp_path, bad_ext)
