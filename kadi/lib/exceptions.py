class KadiException(Exception):
    def __init__(self, message, **kwargs):
        super().__init__(message)
        self.message = message


class KadiStorageError(KadiException):
    """For general errors relating to file storage."""


class KadiFilesizeExceededError(KadiStorageError):
    """For errors relating to exceeded file size."""


class KadiFilesizeMismatchError(KadiStorageError):
    """For errors relating to file size validation."""


class KadiChecksumMismatchError(KadiStorageError):
    """For errors relating to file checksum validation."""


class KadiValidationError(KadiException):
    """For general validation errors."""


class KadiPermissionError(KadiException):
    """For general permissions errors."""


class KadiArgParseError(KadiException):
    """For general argument parsing errors."""
