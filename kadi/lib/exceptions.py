class KadiStorageError(Exception):
    """For general errors relating to file storage."""

class KadiFilesizeError(KadiStorageError):
    """For errors relating to file size."""

class KadiValidationError(Exception):
    """For general validation errors."""

class KadiPermissionError(Exception):
    """For general permissions errors."""
