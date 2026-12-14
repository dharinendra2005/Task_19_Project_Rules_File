"""SecureNote CLI package."""

from secure_note.exceptions import (
    NotFoundError,
    SecureNoteError,
    SecurityError,
    StorageError,
    ValidationError,
)
from secure_note.models import Note
from secure_note.storage import NoteRepository

__version__ = "1.0.0"

__all__ = [
    "NotFoundError",
    "Note",
    "NoteRepository",
    "SecureNoteError",
    "SecurityError",
    "StorageError",
    "ValidationError",
    "__version__",
]
