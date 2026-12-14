"""Example 2 (AFTER AGENTS.md): Explicit Validation & Domain Error Handling.

Demonstrates the validation and exception pattern used in
`src/secure_note/validators.py` and `src/secure_note/cli.py`.
"""

import sys

from secure_note.exceptions import SecureNoteError, ValidationError
from secure_note.models import MAX_TITLE_LENGTH


def validate_title(title: str) -> str:
    """Validate and normalize a note title.

    Args:
        title: Raw title string supplied by the caller.

    Returns:
        Trimmed, non-empty title string.

    Raises:
        ValidationError: If title is blank or exceeds MAX_TITLE_LENGTH.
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


def run_safe_title_check(raw_title: str) -> int:
    """Validate a title and map domain errors to clean CLI exit codes."""
    try:
        valid = validate_title(raw_title)
    except SecureNoteError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Accepted title: {valid}")
    return 0
