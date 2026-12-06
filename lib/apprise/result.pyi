from .common import AWARE_DATE_ISO_FORMAT as AWARE_DATE_ISO_FORMAT, JSON_COMPACT_SEPARATORS as JSON_COMPACT_SEPARATORS
from .logger import NotifyLogEntry as NotifyLogEntry, _NotifyLogStore as _NotifyLogStore
from _typeshed import Incomplete
from collections.abc import Iterable, Iterator
from enum import IntEnum
from typing import TextIO

def _write_json(stream: TextIO, chunks: Iterable[str]) -> None:
    """Write JSON chunks immediately without joining them in memory."""

class AppriseResultStatus(IntEnum):
    """The overall outcome of a single notify() / async_notify() call.

    Values line up with CLI exit codes, so they can be passed to exit().
    """
    SUCCESS = 0
    FAILURE = 1
    NOMATCH = 3
    PARTIAL = 4
    TIMEOUT = 5

class NotifyAttempt:
    """The raw outcome of one service call or retry.

    Optional handling belongs to ``NotifyResult``. TIMEOUT means Apprise
    stopped waiting or skipped an attempt after its deadline.
    """
    status: Incomplete
    elapsed: Incomplete
    end_time: Incomplete
    start_time: Incomplete
    logs: Incomplete
    def __init__(self, status: AppriseResultStatus, elapsed: float = 0.0, logs: Iterable[NotifyLogEntry] | None = None) -> None:
        """Initialize the outcome, duration, and logs for one attempt."""
    def iter_json(self) -> Iterator[str]:
        """Yield this attempt as bounded JSON chunks.

        Logs are read one at a time, including entries retained on disk.
        """
    def write_json(self, stream: TextIO) -> None:
        """Write this attempt to a text stream without joining its logs."""
    def __bool__(self) -> bool:
        """Return ``True`` only when this attempt succeeded."""
    def __iter__(self) -> Iterator[NotifyLogEntry]:
        """Iterate over log entries captured during this attempt."""
    def __repr__(self) -> str:
        """Return a concise representation of the attempt outcome."""

class NotifyResult:
    """The outcome of one service actually being notified this call.

    Contains every NotifyAttempt made for that service in dispatch order.
    Services skipped by priority escalation do not get a result.
    """
    name: Incomplete
    url: Incomplete
    url_id: Incomplete
    tag: Incomplete
    optional: Incomplete
    weight: Incomplete
    max_attempts: Incomplete
    _attempts: Incomplete
    status: Incomplete
    start_time: Incomplete
    end_time: Incomplete
    elapsed: Incomplete
    def __init__(self, name: str, url: str, url_id: str | None = None, tag: tuple[str, ...] = (), optional: bool = False, weight: int = 1, max_attempts: int = 1, attempts: list[NotifyAttempt] | None = None) -> None:
        """Initialize one service result from its ordered attempts."""
    @property
    def attempts(self) -> tuple[NotifyAttempt, ...]:
        """Read-only view of every NotifyAttempt made for this service,
        in the order they were made."""
    def logs(self) -> Iterator[NotifyLogEntry]:
        """Yield every log entry captured across every attempt made for
        this service, sequentially, in the order the calls were made."""
    def iter_json(self) -> Iterator[str]:
        """Yield this service result as bounded JSON chunks."""
    def write_json(self, stream: TextIO) -> None:
        """Write this service result to a text stream in bounded chunks."""
    def __bool__(self) -> bool:
        """Return ``True`` when this service result is successful."""
    def __len__(self) -> int:
        """Return the number of attempts made for this service."""
    def __iter__(self) -> Iterator[NotifyAttempt]:
        """Iterate over this service's attempts in dispatch order."""
    def __repr__(self) -> str:
        """Return a concise representation of the service outcome."""
    def close(self) -> None:
        """Release temporary log storage held by this service result."""

class AppriseResult:
    """The overall outcome of one Apprise.notify() / async_notify() call.

    Wraps an ordered collection of NotifyResult entries (one per service
    actually dispatched) along with the overall AppriseResultStatus.
    """
    status: Incomplete
    _results: Incomplete
    elapsed: Incomplete
    _call_logs: Incomplete
    end_time: Incomplete
    start_time: Incomplete
    def __init__(self, status: AppriseResultStatus = ..., results: list[NotifyResult] | None = None, elapsed: float = 0.0, call_logs: Iterable[NotifyLogEntry] | None = None) -> None:
        """Initialize the overall status and ordered service results."""
    @property
    def results(self) -> tuple[NotifyResult, ...]:
        """Read-only view of every NotifyResult collected this call."""
    def call_logs(self) -> Iterator[NotifyLogEntry]:
        """Yield orchestration logs without loading disk entries at once."""
    @property
    def success_count(self) -> int:
        """Number of dispatched services whose (reflective) status is
        SUCCESS."""
    @property
    def failed_count(self) -> int:
        """Number of dispatched services whose (reflective) status is not
        SUCCESS."""
    @property
    def timeout_count(self) -> int:
        """Number of dispatched services whose status is TIMEOUT."""
    def logs(self) -> Iterator[NotifyLogEntry]:
        """Yield all service and call-level logs in chronological order.

        Each capture is already ordered, so merge them without copying every
        entry into a second list.
        """
    def iter_json(self) -> Iterator[str]:
        """Yield the complete result as bounded JSON chunks.

        Service and call logs remain lazy while the iterator is consumed.
        Keep the result open until iteration finishes.
        """
    def write_json(self, stream: TextIO) -> None:
        """Write the complete result to a text stream in bounded chunks."""
    def __bool__(self) -> bool:
        """Return ``True`` only when the overall notification succeeded."""
    def __len__(self) -> int:
        """Return the number of services that were dispatched."""
    def __iter__(self) -> Iterator[NotifyResult]:
        """Iterate over service results in dispatch order."""
    def __repr__(self) -> str:
        """Return a concise representation of the overall outcome."""
    def close(self) -> None:
        """Release temporary files used by captured result logs."""
    def __enter__(self) -> AppriseResult:
        """Return this result for use as a context manager."""
    def __exit__(self, *_: object) -> None:
        """Release temporary result-log files on context exit."""
