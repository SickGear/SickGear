from .apprise import Apprise as Apprise
from .asset import AppriseAsset as AppriseAsset
from .common import APPRISE_MAX_SERVICE_RETRY as APPRISE_MAX_SERVICE_RETRY
from .exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from .logger import NotifyLogEntry as NotifyLogEntry, _ServiceLogCapture as _ServiceLogCapture, logger as logger
from .plugins.base import NotifyBase as NotifyBase, _delivery_memo as _delivery_memo, _delivery_tracker as _delivery_tracker
from .result import AppriseResult as AppriseResult, AppriseResultStatus as AppriseResultStatus, NotifyAttempt as NotifyAttempt, NotifyResult as NotifyResult
from _typeshed import Incomplete
from collections.abc import Iterator
from typing import Any, Callable

ServiceCall = tuple[NotifyBase, dict[str, Any]]
BatchOutcome = tuple[bool, list[NotifyResult]] | BaseException

def safe_attr(service: NotifyBase, name: str, default: Any) -> Any:
    """Read a plugin attribute, returning ``default`` if it raises.

    This also protects callers when a plugin property fails while being read.
    """
def service_metadata(service: NotifyBase) -> tuple[str, str, str | None, tuple[str, ...], int]:
    """Return ``(name, url, url_id, tags, weight)`` with safe defaults.

    A plugin may fail while providing these details, so each value has a
    simple backup.
    """
def service_crashed(service: NotifyBase, e: BaseException) -> NotifyResult:
    """Log an unexpected dispatch error and return a failed result.

    Service details use safe defaults so a broken plugin cannot hide the
    original failure or stop the rest of the batch.
    """
def dispatch_crashed(e: BaseException) -> None:
    """Log a batch failure that escaped normal service handling.

    With no later priority group to try, the caller receives a failed result
    instead of the exception.
    """
def compute_deadline(service: NotifyBase, call_deadline: float | None) -> float | None:
    """Return the time when Apprise must stop waiting for one service.

    The earlier of these limits wins:

    - The service's ``service_timeout`` setting.
    - The shared deadline created by ``notify(timeout=...)`` for the call.

    The worker receives the same deadline, so time spent in a queue still
    counts. ``None`` means that neither limit is enabled.
    """
def timeout_result(service: NotifyBase, elapsed: float, max_attempts: int) -> NotifyResult:
    """Build a timeout result after Apprise stops waiting for a service.

    The worker may still be running. ``NotifyResult`` handles optional
    services.
    """
def timeout_log_entry(name: str, elapsed: float) -> NotifyLogEntry:
    """Log and return a consistent error entry for a service timeout."""
def validate_timeout(value: int | float) -> float:
    """Validate a timeout value shared by notify()/async_notify()."""
def aggregate_status(ok: bool, results: list[NotifyResult]) -> AppriseResultStatus:
    """Combine service results into SUCCESS, PARTIAL, FAILURE, or TIMEOUT.

    A real success makes a mixed batch PARTIAL; otherwise FAILURE beats
    TIMEOUT.
    """
def template_status(status: AppriseResultStatus, skipped: list) -> AppriseResultStatus:
    """Prevent skipped template entries from reporting a clean success."""
def resolve_retry_count(service: NotifyBase, kwargs: dict[str, Any]) -> int:
    """Consume a retry override and clamp it to the plugin URL limit."""
def configured_max_attempts(service: NotifyBase, kwargs: dict[str, Any]) -> int:
    """Return the attempt limit without consuming the worker's override."""
def finalize_service_result(service: NotifyBase, retry: int, attempts: list[NotifyAttempt]) -> tuple[bool, NotifyResult]:
    """Build one service result from its completed delivery attempts."""

class CallState:
    """Everything one notify() or async_notify() call shares.

    Both entry points settle their options, take the same early exits,
    escalate the same way, and build their results the same way. Only the
    dispatch of a batch differs, so that is all each one keeps for itself.

    This is the outermost of three tiers: one whole call here, one
    priority chain in ``TagChain``, one service's attempts in
    ``RetryRunner``. Tag filtering stays with the ``Apprise`` instance,
    so the few helpers needed for it are reached through ``apprise``.
    """
    __slots__: Incomplete
    apprise: Incomplete
    tag: Incomplete
    log_callback: Incomplete
    log_level: Incomplete
    skipped: list[NotifyBase]
    results: list[NotifyResult]
    chains: list[TagChain]
    start: Incomplete
    deadline: float | None
    capture: Incomplete
    def __init__(self, apprise: Apprise, tag: Any, timeout: int | float, log_callback: Callable[[NotifyLogEntry, NotifyBase | None], None] | None, log_level: int | None) -> None:
        """Settle every per-call option the two entry points share."""
    def __enter__(self) -> CallState:
        """Begin capturing this call's orchestration logs."""
    def __exit__(self, *args: object) -> None:
        """Stop capturing once the call is over."""
    def result(self, status: AppriseResultStatus) -> AppriseResult:
        """Build this call's result, timed from when the call started."""
    def prepare(self, all_calls: list[ServiceCall]) -> list[ServiceCall]:
        """Apply the per-call overrides every service call carries."""
    def escalate(self, all_calls: list[ServiceCall]) -> None:
        """Turn the matched services into independent escalation chains."""
    def rounds(self) -> Iterator[list[TagChain]]:
        """Yield each round of chains that still have a group to try.

        The caller dispatches the chains it is handed and reports each one
        back through ``settle()``, then builds its result with ``finish()``.
        """
    def settle(self, chain: TagChain, outcome: BatchOutcome) -> None:
        """Record one chain's batch, whether it ran or crashed.

        ``outcome`` is the ``(ok, results)`` the dispatch returned, or the
        exception it raised.
        """
    def unprepared(self, e: Exception) -> AppriseResult:
        """Explain a call that never reached a service, and fail it.

        This is for a problem with the call itself: a bad argument, or a
        message Apprise cannot use. A single service that fails is
        reported against that service instead and never comes here.
        """
    def flat(self, outcome: BatchOutcome) -> AppriseResult:
        """Build the result for one batch sent without escalation."""
    def finish(self) -> AppriseResult:
        """Build the result once the chains have nothing left to run."""

class TagChain:
    """Track service groups as they move through a priority chain.

    The chain stops after its first successful group.
    """
    __slots__: Incomplete
    key: Incomplete
    groups: Incomplete
    priorities: Incomplete
    index: int
    succeeded: bool
    def __init__(self, key: str, groups: dict[int, list]) -> None:
        """Prepare one chain from its priority groups."""
    @property
    def exhausted(self) -> bool:
        """True once every priority group has been tried."""
    @property
    def pending(self) -> bool:
        """True while this chain still has a group left to try."""
    @property
    def priority(self) -> int:
        """Priority of the group this chain will try next."""
    @property
    def batch(self) -> list:
        """Services in the group this chain will try next."""
    def settle(self, ok: bool) -> None:
        """Record how the current group did.

        A success finishes the chain.  A failure moves it on to the next,
        less urgent, priority group.
        """
    def crashed(self, e: BaseException) -> None:
        """Record a group that raised, and move the chain along."""

class RetryRunner:
    """Track one service's attempts for both delivery modes.

    The caller runs the service and waits between attempts.
    """
    service: Incomplete
    deadline: Incomplete
    name: Incomplete
    retry: Incomplete
    wait: Incomplete
    log_callback: Incomplete
    log_level: Incomplete
    attempts: list[NotifyAttempt]
    _token: Incomplete
    _memo_token: Incomplete
    def __init__(self, service: NotifyBase, kwargs: dict[str, Any], deadline: float | None) -> None:
        """Prepare the retry options for one service call."""
    @property
    def total(self) -> int:
        """Total attempts allowed, counting the first one."""
    def begin(self, attempt: int) -> float | None:
        """Start an attempt, or record TIMEOUT and return ``None`` if late."""
    def capture(self) -> _ServiceLogCapture:
        """Build the log capture that wraps a single attempt."""
    def crashed(self, e: Exception) -> None:
        """Log a plugin that raised, so it counts as a failed attempt."""
    def record(self, attempt: int, result: bool, started: float, capture: _ServiceLogCapture) -> bool:
        """Store an attempt and return whether the caller can stop early."""
    def delay(self, attempt: int) -> float:
        """Return the retry delay without waiting past the deadline.

        Zero means no wait, including after the final attempt.
        """
    def close(self) -> None:
        """Drop the delivery tracker so it cannot outlive this call."""
    def result(self) -> tuple[bool, NotifyResult]:
        """Return the finished (success, NotifyResult) pair."""

def prepared_failure(service: NotifyBase, kwargs: dict[str, Any]) -> tuple[bool, NotifyResult] | None:
    """Return a failed result for a service that never became callable.

    ``None`` means the service is ready and should be delivered normally.
    """
def call_with_retry(service: NotifyBase, kwargs: dict[str, Any], deadline: float | None) -> tuple[bool, NotifyResult]:
    """Run one service with retries, logging, and a fixed end time.

    Ordered and worker-thread delivery share this path.
    """
