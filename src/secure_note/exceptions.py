"""Custom domain exceptions for SecureNote CLI."""


class SecureNoteError(Exception):
    """Base exception for all SecureNote domain and operational errors."""


class ValidationError(SecureNoteError):
    """Raised when user input fails validation rules."""


class NotFoundError(SecureNoteError):
    """Raised when a requested note cannot be found."""


class StorageError(SecureNoteError):
    """Raised when database or filesystem persistence fails."""


class SecurityError(SecureNoteError):
    """Raised when an operation violates a security constraint."""
