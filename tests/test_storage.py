"""Integration and security tests for SQLite NoteRepository."""

import pytest

from secure_note.exceptions import NotFoundError, ValidationError
from secure_note.storage import NoteRepository


def test_create_and_get_note(repo: NoteRepository) -> None:
    """Creating a note persists fields and retrieves an identical Note."""
    created = repo.create_note(
        title="Task 19",
        content="Verify AGENTS.md compliance.",
        tags=["internship", "AI-Rules"],
    )
    assert created.id == 1
    assert created.tags == ("internship", "ai-rules")

    fetched = repo.get_note(1)
    assert fetched == created


def test_list_notes_orders_newest_first_and_filters_by_tag(
    repo: NoteRepository,
) -> None:
    """Listing returns newest first and respects optional tag filtering."""
    repo.create_note("First", "Body 1", tags=["alpha"])
    repo.create_note("Second", "Body 2", tags=["beta"])

    all_notes = repo.list_notes()
    assert [n.title for n in all_notes] == ["Second", "First"]

    filtered = repo.list_notes(tag="ALPHA")
    assert [n.title for n in filtered] == ["First"]


def test_update_and_delete_note(repo: NoteRepository) -> None:
    """Updating modifies targeted fields; deleting removes the note."""
    note = repo.create_note("Initial", "Old body", tags=["draft"])
    assert note.id is not None

    updated = repo.update_note(note.id, title="Final", tags=["done"])
    assert updated.title == "Final"
    assert updated.content == "Old body"
    assert updated.tags == ("done",)

    repo.delete_note(note.id)
    with pytest.raises(NotFoundError):
        repo.get_note(note.id)


def test_update_without_fields_raises_validation_error(repo: NoteRepository) -> None:
    """Calling update_note with no changed fields fails fast."""
    note = repo.create_note("Title", "Content")
    assert note.id is not None
    with pytest.raises(ValidationError):
        repo.update_note(note.id)


def test_get_and_delete_missing_note_raise_not_found(repo: NoteRepository) -> None:
    """Missing note IDs raise NotFoundError."""
    with pytest.raises(NotFoundError):
        repo.get_note(999)
    with pytest.raises(NotFoundError):
        repo.delete_note(999)


def test_search_prevents_sql_injection_and_wildcard_abuse(
    repo: NoteRepository,
) -> None:
    """SQL injection payloads and literal '%' are treated safely as data."""
    repo.create_note("100% Secure", "Parameter binding works", tags=["security"])
    repo.create_note("Plain Note", "Nothing special here", tags=["general"])

    injection_payload = "' OR '1'='1'; DROP TABLE notes; --"
    assert repo.search_notes(injection_payload) == []

    # Table remains intact and literal '%' matches only the note containing '%'.
    percent_matches = repo.search_notes("%")
    assert [n.title for n in percent_matches] == ["100% Secure"]
    assert len(repo.list_notes()) == 2
