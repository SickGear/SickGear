import contextlib
import contextvars
import logging
import types
from .common import AWARE_DATE_ISO_FORMAT as AWARE_DATE_ISO_FORMAT, JSON_COMPACT_SEPARATORS as JSON_COMPACT_SEPARATORS
from .exception import AppriseDiskIOError as AppriseDiskIOError
from .plugins.base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from collections.abc import Iterator
from datetime import datetime
from typing import Any, Callable

LOGGER_NAME: str
_active_capture: contextvars.ContextVar[_ServiceLogCapture | None]
_active_call_capture: contextvars.ContextVar[_ServiceLogCapture | None]

def trace(self, message, *args, **kwargs) -> None:
    """
    Verbose Debug Logging - Trace
    """
def deprecate(self, message, *args, **kwargs) -> None:
    """Deprication Warning Logging."""

logger: Incomplete
_quiet_logs: contextvars.ContextVar[bool]

class _QuietLogsFilter(logging.Filter):
    """Drops Apprise's log records while quiet_logs() is active."""
    def filter(self, record: logging.LogRecord) -> bool:
        """Keep the record unless this context asked for quiet."""

_QUIET_LOGS_FILTER: Incomplete

@contextlib.contextmanager
def quiet_logs() -> Iterator[None]:
    """Suppress Apprise logs in the current execution context.

    - Cover the Apprise logger and the apprise.* loggers that exist when
      the block starts. Python's own logging is never changed.
    - Leave other threads and tasks unchanged.
    """
def _safe_internal_log(level: int, message: str, *args: Any) -> None:
    """Report a capture problem without letting logging handlers raise."""

class NotifyLogEntry:
    """A log entry captured during notification processing."""
    message: Incomplete
    level: Incomplete
    time: Incomplete
    def __init__(self, level: str, message: str, time: datetime | None = None) -> None:
        """Initialize a captured message and its UTC timestamp."""
    def __eq__(self, other: object) -> bool:
        """Check equality of two entries by their (time, level, message)."""
    def __hash__(self) -> int:
        """Hash on the same (time, level, message) for __eq__ uses."""
    def __lt__(self, other: NotifyLogEntry) -> bool:
        """Order by time alone, for chronological playback"""
    def __le__(self, other: NotifyLogEntry) -> bool:
        """Order by time alone, for chronological playback"""
    def __gt__(self, other: NotifyLogEntry) -> bool:
        """See __lt__."""
    def __ge__(self, other: NotifyLogEntry) -> bool:
        """See __lt__."""
    def asdict(self) -> dict[str, Any]:
        """Return this entry as a plain, JSON-serializable dict."""
    def json(self) -> str:
        """Return this entry as a JSON string."""
    def __str__(self) -> str:
        """Format the entry like a conventional Python log line."""
    def __repr__(self) -> str:
        """Return an unambiguous representation of this entry."""

class _LogCaptureBudget:
    """Share result-log memory and disk limits across one notify call."""
    _HEADER: Incomplete
    _LINK: Incomplete
    _END: Incomplete
    _LIMIT_MESSAGE: str
    _DISK_MESSAGE: str
    memory_size: Incomplete
    disk_size: Incomplete
    memory_used: int
    disk_used: int
    disk_failed: bool
    _disk: Any | None
    _store_count: int
    _reported_warnings: set[str]
    _lock: Incomplete
    def __init__(self, memory_size: int = 0, disk_size: int = 0) -> None:
        """Set byte limits; a zero disk limit keeps memory unbounded."""
    def register_store(self) -> None:
        """Keep shared disk storage open for one capture store."""
    def reserve_memory(self, size: int) -> bool:
        """Reserve memory for one entry before it spills to disk."""
    def claim_warning(self, message: str) -> bool:
        """Return true once for each storage warning in this notify call."""
    def write(self, payload: bytes, previous: int | None) -> tuple[int | None, str | None]:
        """Write one entry and return its offset or a safe warning."""
    def read(self, offset: int) -> tuple[bytes, int]:
        """Read and validate one serialized entry at an owned offset."""
    def release_store(self) -> None:
        """Close shared disk storage after its final capture is released."""

class _NotifyLogStore:
    """Keep captured entries in memory, spilling later entries to disk."""
    _LIMIT_MESSAGE: Incomplete
    _DISK_MESSAGE: Incomplete
    _READ_MESSAGE: str
    _budget: Incomplete
    _memory: list[NotifyLogEntry]
    _first_offset: int | None
    _last_offset: int | None
    _disk_count: int
    _notice: NotifyLogEntry | None
    _closed: bool
    _lock: Incomplete
    def __init__(self, budget: _LogCaptureBudget) -> None:
        """Create an empty store using the call's shared byte budget."""
    @staticmethod
    def _encode(entry: NotifyLogEntry) -> bytes:
        """Serialize an entry for length-prefixed disk storage."""
    @staticmethod
    def _decode(payload: bytes) -> NotifyLogEntry:
        """Restore an entry read from disk."""
    def append(self, entry: NotifyLogEntry) -> None:
        """Append an entry without allowing storage errors to escape."""
    def _set_notice(self, message: str, log: bool = True) -> None:
        """Retain one bounded warning when entries must be discarded."""
    def __iter__(self) -> Iterator[NotifyLogEntry]:
        """Yield retained entries in capture order."""
    def __len__(self) -> int:
        """Return the number of retained entries and any storage warning."""
    def __getitem__(self, index: int | slice) -> NotifyLogEntry | list[NotifyLogEntry]:
        """Return an entry or slice using normal sequence behavior."""
    def __eq__(self, other: object) -> bool:
        """Compare retained entries with another iterable."""
    def close(self) -> None:
        """Release any temporary file owned by this store."""
    def __del__(self) -> None:
        """Best-effort cleanup when callers do not close the result."""

class _ServiceLogCapture(logging.Handler):
    """Capture logs for one service or one notification call.

    The capture mode depends on ``service``:

    - A service captures entries from its current notification attempt.
    - ``service=None`` captures orchestration entries for the whole call.

    ``log_callback`` receives entries live and should return promptly.
    """
    _budget: Incomplete
    _entries: Incomplete
    _logger: Incomplete
    _service: Incomplete
    _log_callback: Incomplete
    _token: contextvars.Token | None
    _call_token: contextvars.Token | None
    _in_emit: bool
    def __init__(self, service: NotifyBase | None = None, log_callback: Callable[[NotifyLogEntry, NotifyBase | None], None] | None = None, level: int = ..., memory_size: int = 0, disk_size: int = 0) -> None:
        """Prepare a service-level or call-level log handler."""
    def emit(self, record: logging.LogRecord) -> None:
        """Store a record owned by this capture."""
    def _emit(self, record: logging.LogRecord) -> None:
        """Process a record after the reentrancy check."""
    def _invoke_log_callback(self, entry: NotifyLogEntry, callback: Callable[[NotifyLogEntry, NotifyBase | None], None]) -> None:
        """Call ``log_callback(entry, service)``.

        ``service`` is ``None`` for call-level entries. The return value is
        ignored.
        """
    @property
    def entries(self) -> _NotifyLogStore:
        """Return entries captured at or above this handler's level."""
    def __enter__(self) -> _ServiceLogCapture:
        """Attach the handler and mark its capture context."""
    def __exit__(self, *_: object) -> None:
        """Detach the handler and restore the enclosing capture."""

class LogCapture:
    '''A class used to allow one to instantiate loggers that write to memory
    for temporary purposes. e.g.:

    1.  with LogCapture() as captured:
    2.
    3.      # Send our notification(s)
    4.      aobj.notify("hello world")
    5.
    6.      # retrieve our logs produced by the above call via our
    7.      # `captured` StringIO object we have access to within the `with`
    8.      # block here:
    9.      print(captured.getvalue())
    '''
    __buffer_ptr: Incomplete
    __path: Incomplete
    __delete: Incomplete
    __level: Incomplete
    __restore_level: Incomplete
    __logger: Incomplete
    __handler: Incomplete
    def __init__(self, path=None, level=None, name=..., delete: bool = True, fmt: str = '%(asctime)s - %(levelname)s - %(message)s') -> None:
        """Instantiate a temporary log capture object.

        If a path is specified, then log content is sent to that file instead
        of a StringIO object.

        You can optionally specify a logging level such as logging.INFO if you
        wish, otherwise by default the script uses whatever logging has been
        set globally. If you set delete to `False` then when using log files,
        they are not automatically cleaned up afterwards.

        Optionally over-ride the fmt as well if you wish.
        """
    def __enter__(self):
        """Allows logger manipulation within a 'with' block."""
    def __exit__(self, exc_type: type[BaseException] | None, exc_value: BaseException | None, tb: types.TracebackType | None):
        """Removes the handler gracefully when the with block has completed."""
