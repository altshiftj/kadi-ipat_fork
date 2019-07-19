class KadiStorageError(Exception):
    """For general errors relating to file storage."""

class KadiFilesizeExceededError(KadiStorageError):
    """For errors relating to exceeded file size."""

class KadiFilesizeMismatchError(KadiStorageError):
    """For errors relating to file size validation."""

class KadiChecksumMismatchError(KadiStorageError):
    """For errors relating to file checksum validation."""

class KadiValidationError(Exception):
    """For general validation errors."""

class KadiPermissionError(Exception):
    """For general permissions errors."""
