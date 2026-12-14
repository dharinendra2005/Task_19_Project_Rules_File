"""Domain models and field constraints for SecureNote CLI."""

from dataclasses import dataclass

MAX_TITLE_LENGTH: int = 120
MAX_CONTENT_LENGTH: int = 10_000
MAX_TAG_LENGTH: int = 30
MAX_TAGS_COUNT: int = 10
ALLOWED_EXPORT_EXTENSIONS: tuple[str, ...] = (".md", ".json")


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
