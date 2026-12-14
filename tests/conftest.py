"""Shared pytest fixtures for SecureNote test suite."""

from pathlib import Path

import pytest

from secure_note.storage import NoteRepository


@pytest.fixture
def repo(tmp_path: Path) -> NoteRepository:
    """Provide an isolated NoteRepository backed by a temporary SQLite database."""
    db_path = tmp_path / "test_notes.db"
    return NoteRepository(db_path)


@pytest.fixture
def export_dir(tmp_path: Path) -> Path:
    """Provide an isolated temporary directory for file exports."""
    target = tmp_path / "exports"
    target.mkdir(parents=True, exist_ok=True)
    return target
