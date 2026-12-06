from _typeshed import Incomplete

class AppriseException(Exception):
    """Base class for exceptions raised by Apprise."""
    error_code: Incomplete
    def __init__(self, message, error_code: int = 0) -> None: ...

class ApprisePluginException(AppriseException):
    """Raised when a notification plugin cannot complete an operation."""
    def __init__(self, message, error_code: int = 600) -> None: ...

class AppriseImproperlyConfigured(AppriseException, TypeError, ValueError, AttributeError):
    """Raised when Apprise receives missing, invalid, or conflicting settings.

    It remains compatible with code that catches the built-in exceptions
    historically raised for these errors: ``TypeError``, ``ValueError``, and
    ``AttributeError``.
    """
    def __init__(self, message, error_code=...) -> None: ...

class AppriseTemplateError(AppriseImproperlyConfigured):
    """Raised for undeclared, missing, or invalid template values.

    ``variable`` is for local logs only because it may reveal configuration
    details.
    """
    variable: Incomplete
    def __init__(self, message, variable=None, error_code=...) -> None: ...

class AppriseDiskIOError(AppriseException, OSError):
    """Raised when a disk I/O operation fails."""
    errno: Incomplete
    strerror: Incomplete
    def __init__(self, message, error_code=...) -> None: ...
    def __str__(self) -> str:
        """Return the original message while exposing standard I/O details."""

class AppriseInvalidData(AppriseException):
    """Raised when Apprise cannot safely use supplied or stored data."""
    def __init__(self, message, error_code=...) -> None: ...

class AppriseFileNotFound(AppriseDiskIOError, FileNotFoundError):
    """Raised when an attachment or stored file cannot be found."""
    def __init__(self, message) -> None: ...
