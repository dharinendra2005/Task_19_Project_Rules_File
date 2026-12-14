"""Input validation and secure path resolution helpers."""

import re
from pathlib import Path

from secure_note.exceptions import SecurityError, ValidationError
from secure_note.models import (
    ALLOWED_EXPORT_EXTENSIONS,
    MAX_CONTENT_LENGTH,
    MAX_TAG_LENGTH,
    MAX_TAGS_COUNT,
    MAX_TITLE_LENGTH,
)

_TAG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_SAFE_FILENAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def validate_title(title: str) -> str:
    """Validate and normalize a note title.

    Args:
        title: Raw title string supplied by the caller.

    Returns:
        Trimmed, non-empty title string.

    Raises:
        ValidationError: If title is not a string, is blank, or exceeds max length.
    """
    if not isinstance(title, str):
        raise ValidationError("Title must be a string.")
    cleaned = title.strip()
    if not cleaned:
        raise ValidationError("Title cannot be empty or whitespace.")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValidationError(
            f"Title exceeds maximum length of {MAX_TITLE_LENGTH} characters."
        )
    return cleaned


def validate_content(content: str) -> str:
    """Validate note content body.

    Args:
        content: Raw note body text.

    Returns:
        Trimmed, non-empty content string.

    Raises:
        ValidationError: If content is not a string, is blank, or exceeds max length.
    """
    if not isinstance(content, str):
        raise ValidationError("Content must be a string.")
    cleaned = content.strip()
    if not cleaned:
        raise ValidationError("Content cannot be empty or whitespace.")
    if len(cleaned) > MAX_CONTENT_LENGTH:
        raise ValidationError(
            f"Content exceeds maximum length of {MAX_CONTENT_LENGTH} characters."
        )
    return cleaned


def validate_tags(tags: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    """Validate and deduplicate note tags.

    Args:
        tags: Sequence of raw tag strings, or None.

    Returns:
        Ordered tuple of unique lowercase validated tags.

    Raises:
        ValidationError: If tag count or format is invalid.
    """
    if not tags:
        return ()

    normalized: list[str] = []
    seen: set[str] = set()
    for raw_tag in tags:
        if not isinstance(raw_tag, str):
            raise ValidationError("Each tag must be a string.")
        tag = raw_tag.strip().lower()
        if not tag:
            continue
        if len(tag) > MAX_TAG_LENGTH:
            raise ValidationError(
                f"Tag '{tag}' exceeds maximum length of {MAX_TAG_LENGTH} characters."
            )
        if not _TAG_PATTERN.match(tag):
            raise ValidationError(
                f"Tag '{tag}' may contain only lowercase letters, digits, '-' and '_'."
            )
        if tag not in seen:
            seen.add(tag)
            normalized.append(tag)

    if len(normalized) > MAX_TAGS_COUNT:
        raise ValidationError(f"A note can have at most {MAX_TAGS_COUNT} tags.")
    return tuple(normalized)


def validate_note_id(note_id: int) -> int:
    """Validate that a note ID is a positive integer.

    Args:
        note_id: Candidate integer identifier.

    Returns:
        Validated positive integer ID.

    Raises:
        ValidationError: If note_id is not a positive integer.
    """
    if isinstance(note_id, bool) or not isinstance(note_id, int) or note_id <= 0:
        raise ValidationError("Note ID must be a positive integer.")
    return note_id


def validate_search_query(query: str) -> str:
    """Validate a search keyword query.

    Args:
        query: Search text provided by the user.

    Returns:
        Trimmed, non-empty search query string.

    Raises:
        ValidationError: If the query is blank or overly long.
    """
    if not isinstance(query, str):
        raise ValidationError("Search query must be a string.")
    cleaned = query.strip()
    if not cleaned:
        raise ValidationError("Search query cannot be empty.")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise ValidationError(
            f"Search query exceeds maximum length of {MAX_TITLE_LENGTH} characters."
        )
    return cleaned


def resolve_safe_export_path(
    base_dir: Path,
    filename: str,
    allowed_extensions: tuple[str, ...] = ALLOWED_EXPORT_EXTENSIONS,
) -> Path:
    """Resolve an export filename safely within a base directory.

    Rejects null bytes, directory separators, parent traversal ('..'),
    disallowed extensions, and any resolved path escaping base_dir.

    Args:
        base_dir: Trusted directory where exported files are allowed.
        filename: User-supplied output filename (without directory components).
        allowed_extensions: Permitted lowercase file suffixes.

    Returns:
        Resolved Path guaranteed to stay inside base_dir.

    Raises:
        SecurityError: If path traversal or unsafe filename characters are detected.
        ValidationError: If filename is blank or uses an unsupported extension.
    """
    if not isinstance(filename, str) or not filename.strip():
        raise ValidationError("Export filename cannot be empty.")

    cleaned_name = filename.strip()
    # Reject null bytes and directory traversal / path separators before resolving.
    if "\x00" in cleaned_name:
        raise SecurityError("Invalid null byte in export filename.")
    if "/" in cleaned_name or "\\" in cleaned_name or ".." in cleaned_name:
        raise SecurityError(
            "Export filename must not contain path separators or traversal sequences."
        )
    if not _SAFE_FILENAME_PATTERN.match(cleaned_name):
        raise ValidationError(
            "Export filename may contain only letters, digits, '.', '-', and '_'."
        )

    suffix = Path(cleaned_name).suffix.lower()
    if suffix not in allowed_extensions:
        allowed = ", ".join(allowed_extensions)
        raise ValidationError(f"Unsupported export extension. Allowed: {allowed}.")

    resolved_base = base_dir.resolve()
    target_path = (resolved_base / cleaned_name).resolve()
    if not target_path.is_relative_to(resolved_base):
        raise SecurityError("Resolved export path escapes the export directory.")
    return target_path
