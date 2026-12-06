import concurrent.futures as cf
from . import __version__ as __version__, common as common, plugins as plugins
from .apprise_attachment import AppriseAttachment as AppriseAttachment
from .apprise_config import AppriseConfig as AppriseConfig
from .asset import AppriseAsset as AppriseAsset
from .common import ContentLocation as ContentLocation, JSON_COMPACT_SEPARATORS as JSON_COMPACT_SEPARATORS
from .config.base import ConfigBase as ConfigBase
from .conversion import convert_between as convert_between
from .dispatch import CallState as CallState, RetryRunner as RetryRunner, ServiceCall as ServiceCall, call_with_retry as call_with_retry, compute_deadline as compute_deadline, configured_max_attempts as configured_max_attempts, prepared_failure as prepared_failure, service_crashed as service_crashed, service_metadata as service_metadata, timeout_result as timeout_result
from .emojis import apply_emojis as apply_emojis
from .exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, AppriseTemplateError as AppriseTemplateError
from .locale import AppriseLocale as AppriseLocale
from .logger import NotifyLogEntry as NotifyLogEntry, logger as logger
from .manager_plugins import NotificationManager as NotificationManager
from .plugins.base import NotifyBase as NotifyBase, _PAYLOAD_PRECAPPED as _PAYLOAD_PRECAPPED
from .result import AppriseResult as AppriseResult, AppriseResultStatus as AppriseResultStatus, NotifyResult as NotifyResult
from .tag import AppriseTag as AppriseTag
from .template import NotifyTemplate as NotifyTemplate
from .utils.cwe312 import cwe312_loggable as cwe312_loggable
from .utils.json import AppriseJSONEncoder as AppriseJSONEncoder
from .utils.logic import is_exclusive_match as is_exclusive_match
from .utils.parse import parse_list as parse_list, parse_urls as parse_urls
from .utils.template import normalize_name as normalize_name, resolve_values as resolve_values, validate_overrides as validate_overrides
from _typeshed import Incomplete
from collections.abc import Generator, Iterator, Mapping, Sequence, Set as AbstractSet
from typing import Any, Callable

N_MGR: Incomplete
_ABANDON_GRACE_SECONDS: float
ESCAPE_SEQUENCE_RE: Incomplete

def decode_escapes(content: str) -> str:
    """Return ``content`` with its backslash escapes interpreted."""

_shared_executor: cf.ThreadPoolExecutor | None
_shared_executor_lock: Incomplete

def get_shared_executor() -> cf.ThreadPoolExecutor:
    """Return the shared service worker pool, creating it when first used."""

_coordinator_executor: cf.ThreadPoolExecutor | None
_coordinator_executor_lock: Incomplete

def get_coordinator_executor() -> cf.ThreadPoolExecutor:
    """Return the shared coordinator thread pool, creating it on first use."""
def submit_with_context(executor: cf.Executor, function: Callable, *args: Any) -> cf.Future:
    """Submit work with a copy of the caller's logging context."""

_abandoned_futures: list[tuple[cf.Future, str, str]]
_abandoned_futures_lock: Incomplete

def track_abandoned_future(future: cf.Future, name: str, url: str) -> None:
    """Record one abandoned-but-still-running service call."""
def any_abandoned_calls_still_running() -> bool:
    """True if any abandoned service call is still actually running."""
def abandoned_call_descriptions() -> list[str]:
    '''Return "name (url)" for each still-running abandoned call.'''

class Apprise:
    """Manage and dispatch messages to Apprise services.

    A service is any loaded notification plugin. It is not necessarily a push
    notification server: email, IRC, XMPP, desktop integrations, webhooks, and
    other custom protocols all use the same service interface.
    """
    services: Incomplete
    asset: Incomplete
    locale: Incomplete
    debug: Incomplete
    location: Incomplete
    _log_callback: Incomplete
    _log_level: Incomplete
    def __init__(self, services: str | dict | NotifyBase | AppriseConfig | ConfigBase | Sequence[str | dict | NotifyBase | AppriseConfig | ConfigBase] | AbstractSet[str | NotifyBase | AppriseConfig | ConfigBase] | None = None, asset: AppriseAsset | None = None, location: ContentLocation | None = None, debug: bool = False, log_callback: Callable[[NotifyLogEntry, NotifyBase | None], None] | None = None, log_level: int | None = None) -> None:
        """Initialize the manager and optionally load one or more services.

        ``services`` may be a URL, a URL dictionary, an instantiated
        notification or configuration plugin, an :class:`AppriseConfig`
        object, or a list containing any mixture of these. URL-based services
        are instantiated with ``asset``; when no asset is supplied, a default
        :class:`AppriseAsset` is created and shared with them.

        ``location`` applies an optional :class:`ContentLocation` restriction
        when attachments are prepared. For example, callers can prevent a
        remotely sourced request from attaching local content. A value of
        ``None`` leaves attachment locations unrestricted.

        ``log_callback`` receives captured entries synchronously as
        ``callback(entry, service)``. ``service`` is the plugin associated with
        the entry, or ``None`` for orchestration messages exposed through
        :meth:`AppriseResult.call_logs`. ``log_level`` controls the minimum
        captured level and defaults to ``WARNING``, or ``INFO`` when a callback
        is configured. Both settings may be overridden by an individual call
        to :meth:`notify` or :meth:`async_notify`.
        """
    @staticmethod
    def instantiate(url: str | dict, asset: AppriseAsset | None = None, tag: str | Sequence[str] | AbstractSet[str] | None = None, suppress_exceptions: bool = True) -> NotifyBase | None:
        """Create a notification service from a URL or URL dictionary.

        A string is parsed as an Apprise URL. A dictionary supplies the parsed
        constructor components directly and must contain at least ``schema``
        so the matching plugin can be selected. ``tag`` replaces the tags in
        the parsed data, and ``asset`` is passed to the plugin instance.

        Invalid, unsupported, or disabled services return ``None``. Plugin
        constructor errors are also converted to ``None`` when
        ``suppress_exceptions`` is true; setting it to false lets those errors
        reach the caller.

        An example of a url dictionary object might look like:
          {
            schema: 'mailto',
            host: 'google.com',
            user: 'myuser',
            password: 'mypassword',
          }

        Alternatively the string is much easier to specify:
          mailto://user:mypassword@google.com

        The dictionary form is particularly useful to callers that use
        :meth:`details` to discover the fields supported by a plugin and then
        build those fields programmatically.
        """
    def add(self, services: str | dict | NotifyBase | AppriseConfig | ConfigBase | Sequence[str | dict | NotifyBase | AppriseConfig | ConfigBase] | AbstractSet[str | NotifyBase | AppriseConfig | ConfigBase], asset: AppriseAsset | None = None, tag: str | Sequence[str] | AbstractSet[str] | None = None) -> bool:
        """Add one or more notification services or configuration sources.

        A string may contain one or more URLs and is split with
        :func:`parse_urls`. Dictionaries are treated as parsed URL components.
        Existing :class:`NotifyBase`, :class:`ConfigBase`, and
        :class:`AppriseConfig` objects are stored directly.

        ``asset`` overrides the manager's shared asset for services created
        from URLs or dictionaries. ``tag`` associates one or more tags with
        those newly created services so they can be selected by
        :meth:`notify`, :meth:`async_notify`, or :meth:`find`.

        The return value is true only when every supplied item was accepted.
        Valid items are retained even if another item in the same collection
        is invalid.
        """
    def clear(self) -> None:
        """Remove all directly loaded services and configuration sources."""
    def find(self, tag: Any = ..., match_always: bool = True, template: dict | None = None, resolve: bool = True, report: list | None = None) -> Iterator[NotifyBase]:
        """Yield loaded services that match ``tag``.

        Services from configuration sources are flattened into the same
        sequence used for delivery. Top-level tags are alternatives (OR),
        while nested collections are intersections (AND). For example,
        ``[('a', 'b'), 'c']`` means ``(a AND b) OR c``.

        When ``match_always`` is true, services tagged ``always`` are yielded
        even when the requested filter would not otherwise select them.

        ``template`` supplies values for pending ``${NAME}`` entries. A
        value not given here falls back to the configuration's own default
        and then to ``APPRISE_TEMPLATE_<NAME>``. Names are case-insensitive,
        unused names are ignored, and a blank value reads as no value.
        Unresolved entries are skipped and may be added to ``report``. Set
        ``resolve=False`` to return pending entries unchanged.
        """
    @staticmethod
    def _entry_services(entry: Any) -> list:
        """Return the services one loaded entry stands for."""
    def _log_unused_template_names(self, template: Mapping, loaded: list) -> None:
        """Acknowledge supplied names that no loaded template uses.

        ``loaded`` holds the services each entry already returned, so no
        configuration source is read a second time here.
        """
    @staticmethod
    def _resolve_template(service: NotifyTemplate, template: dict | None) -> NotifyBase | None:
        """Build a pending service, or return ``None`` when values are missing.

        Missing variable names are written only to the local log.
        """
    @staticmethod
    def _filter_entries(tag):
        """Return top-level filter entries in a stable order.

        Sets are sorted because they have no order. Lists and tuples keep the
        order supplied by the caller.
        """
    @staticmethod
    def _parse_filter_tokens(tag):
        """Return a flat list of parsed tokens from any supported tag filter.

        Filters may be strings, :class:`AppriseTag` objects, lists, or nested
        AND groups. Match-all filters return an empty list.
        """
    @staticmethod
    def _filter_has_explicit_priority(tag):
        """Return whether a filter selects an exact priority.

        Exact priorities use flat dispatch; other filters use escalation.
        """
    @staticmethod
    def _service_priority_for_tag_name(service, tag_name):
        """Return the dispatch priority stored on *service* for *tag_name*.

        Missing tags and plain strings use priority zero.
        """
    @staticmethod
    def _parse_retry_filter_tokens(tag):
        """Parse retry-bearing filter tokens once for all matched services."""
    @staticmethod
    def _match_service_retry(service, retry_tokens):
        """Return the first retry override matching ``service``.

        Plain tokens match names; priority tokens also require that priority.
        """
    @staticmethod
    def _inject_per_service_retries(all_calls, tag):
        """Add the first matching retry override to each service call."""
    @staticmethod
    def _resolve_call_level(effective_log_level: int | None, effective_log_callback: Callable[[NotifyLogEntry, NotifyBase | None], None] | None) -> int:
        """Resolve the explicit level or the callback-aware default."""
    @staticmethod
    def _build_tag_chains(all_calls, tag):
        '''Group *all_calls* into per-OR-token escalation chains.

        Returns {chain_key: {priority: [(service, kwargs)]}}.
        Each service joins its first matching OR chain; unmatched services
        use ``""``. Match-all filters create one ``""`` chain.
        '''
    @staticmethod
    def _split_and_dispatch(batch: list[ServiceCall], call_deadline: float | None = None) -> tuple[bool, list[NotifyResult]]:
        """Dispatch sequential and parallel subsets of ``batch``.

        Results keep the caller's original order. ``call_deadline`` is passed
        through to the dispatch helpers.
        """
    @staticmethod
    async def _split_and_dispatch_async(batch: list[ServiceCall], call_deadline: float | None = None) -> tuple[bool, list[NotifyResult]]:
        """Dispatch sequential and asynchronous subsets of ``batch``.

        Both subsets run together without blocking the event loop. Results
        retain their original order.
        """
    def notify(self, body: str | bytes, title: str | bytes = '', notify_type: str | common.NotifyType = ..., body_format: str | None = None, tag: Any = ..., match_always: bool = True, attach: Any = None, interpret_escapes: bool | None = None, template: dict | None = None, timeout: int | float = 0, log_callback: Callable[[NotifyLogEntry, NotifyBase | None], None] | None = None, log_level: int | None = None) -> AppriseResult:
        '''Send a notification to all the plugins previously loaded.

        If the body_format specified is NotifyFormat.MARKDOWN, it will be
        converted to HTML if the Notification type expects this.

        if the tag is specified (either a string or a set/list/tuple of
        strings), then only the notifications flagged with that tagged value
        are notified.  By default, all added services are notified
        (tag=MATCH_ALL_TAG)

        Delivery and message-validation outcomes return ``AppriseResult``.
        ``bool(result)`` preserves the previous True/False behavior, while its
        status distinguishes success, failure, no match, and timeout. Iterate
        the result to inspect each service actually dispatched:

            result = apobj.notify(body="hello")
            for service_result in result:
                print(service_result.name, bool(service_result))

        ``result.logs()`` combines service and orchestration entries in time
        order. Orchestration-only entries are also available in ``call_logs``.

        A filter tag may carry an optional priority prefix and/or retry suffix:

          "endpoint"       -> match all entries; escalate by priority
          "3:endpoint"     -> match ONLY priority-3 entries; flat dispatch
          "endpoint:2"     -> match all entries; retry each up to 2 times
          "3:endpoint:2"   -> exclusive priority-3 match with 2 retries

        When no priority prefix is given, matched services are grouped by
        their configured tag priority and dispatched in ascending order
        (lowest number = highest urgency).  If every service in the lowest
        priority group succeeds, Apprise returns success immediately without
        running higher-numbered priority groups (escalation chain).

        When an explicit priority prefix IS given (e.g. "3:endpoint"), only
        services whose matching tag carries that exact priority are notified,
        and all matched services are dispatched as a single flat batch.

        Attach can contain a list of attachment URLs.  attach can also be
        represented by an AttachBase() (or list of) object(s). This identifies
        the products you wish to notify

        Set interpret_escapes to True if you want to pre-escape a string such
        as turning a 
 into an actual new line, etc.

        ``template`` supplies values for any YAML configuration entry
        written with ``${NAME}``.  A value not given here is looked for
        in the configuration\'s own defaults and then in
        ``APPRISE_TEMPLATE_<NAME>``. Blank call values are ignored, while
        an empty configuration default remains valid. An entry still missing
        a value is skipped, and the overall status reports PARTIAL rather
        than SUCCESS.

        ``timeout`` limits the entire call in seconds; unfinished services
        report TIMEOUT. The earlier call or service limit applies. A value of
        0 leaves only the service limit active. Values must be finite,
        non-negative numbers; invalid values raise
        ``AppriseImproperlyConfigured``.

        log_callback overrides the instance default for this call. It must be
        synchronous; schedule any async work from inside the callback.
        ``service`` is ``None`` for a call-level entry (see
        ``result.call_logs()`` above).

        log_level overrides the capture level for this call. It defaults to
        WARNING, or INFO when a log_callback is active. Use DEBUG or TRACE for
        more detail.
        '''
    async def async_notify(self, *args: Any, **kwargs: Any) -> AppriseResult:
        """Asynchronously notify all loaded plugins.

        Arguments and results match :meth:`notify`, including ``timeout``,
        ``log_callback``, and ``log_level``.
        """
    def _create_notify_calls(self, *args, **kwargs):
        """Creates notifications for all the plugins loaded.

        Returns a list of (service, notify() kwargs) tuples for plugins with
        parallelism disabled and another list for plugins with parallelism
        enabled.
        """
    def _create_notify_gen(self, body, title: str = '', notify_type=..., body_format=None, tag=..., match_always: bool = True, attach=None, interpret_escapes=None, template=None, report=None) -> Generator[Incomplete]:
        """Internal generator function for _create_notify_calls().

        A service that raises while its content is prepared is still
        yielded, carrying its exception, so dispatch reports it only if a
        chain actually reaches it.
        """
    @staticmethod
    def _notify_sequential(*services_kwargs: ServiceCall, call_deadline: float | None = None) -> tuple[bool, list[NotifyResult]]:
        """Process a list of notify() calls one at a time, in order.

        Calls with deadlines use the shared executor so Apprise can stop
        waiting on a blocked service while preserving result order.
        """
    @staticmethod
    def _notify_parallel_threadpool(*services_kwargs: ServiceCall, call_deadline: float | None = None) -> tuple[bool, list[NotifyResult]]:
        """Process a list of notify() calls in parallel via a thread pool.

        Each worker handles retries and deadlines for one service. Timed-out
        workers may keep running, but Apprise stops waiting.
        """
    @staticmethod
    async def _notify_parallel_asyncio(*services_kwargs: ServiceCall, call_deadline: float | None = None) -> tuple[bool, list[NotifyResult]]:
        """Process a list of async_notify() calls concurrently via asyncio.

        Each coroutine handles one service, including retry and wait logic.
        The outer wait_for() keeps one stuck service from blocking its peers.

        A timeout means Apprise stops waiting and reports TIMEOUT. If the
        plugin is running sync work in a worker thread, that work may still
        finish later.
        """
    def json(self, lang: str | None = None, show_requirements: bool = False, show_disabled: bool = False, indent: int | None = None, path: str | None = None) -> str | bool:
        """Returns a json response associated with the Apprise object."""
    def details(self, lang: str | None = None, show_requirements: bool = False, show_disabled: bool = False) -> dict[str, Any]:
        """Returns the details associated with the Apprise object."""
    def template_vars(self, tag: Any = ..., match_always: bool = True) -> dict[str, dict]:
        '''Summarize the template variables used by loaded entries.

        Returns a mapping of variable name to a small summary::

            {"api_key":   {"default": None, "services": 2},
             "smtp_host": {"default": "smtp.example.com", "services": 1}}

        ``default`` is ``None`` when no configuration default applies, either
        because none was written or because two configurations disagreed on
        one. A value may still arrive from ``APPRISE_TEMPLATE_<NAME>``, so
        ``None`` does not always mean the caller has to supply it. Defaults
        are configuration content and should only be shared with authorized
        users.
        '''
    def urls(self, privacy: bool = False) -> list[str]:
        """Returns all of the loaded URLs defined in this apprise object."""
    def pop(self, index: int) -> NotifyBase:
        """Remove and return the notification service at ``index``.

        Indexing uses the flattened service view: directly added plugins and
        plugins discovered inside configuration sources share one continuous
        sequence. Configuration containers are never popped by this method.
        When ``index`` identifies one of their services, that service is
        removed from the container while the configuration source remains
        loaded. An out-of-range index raises :class:`IndexError`.
        """
    def __getitem__(self, index: int) -> NotifyBase:
        """Return a service by its index in the flattened service view.

        Configuration sources themselves are not addressable here. Their
        discovered services occupy positions in the same sequence as services
        added directly. An out-of-range index raises :class:`IndexError`.
        """
    def __getstate__(self) -> dict[str, object]:
        """Pickle Support dumps()"""
    def __setstate__(self, state: dict[str, object]) -> None:
        """Pickle Support loads()"""
    def __bool__(self) -> bool:
        """Allows the Apprise object to be wrapped in an 'if statement'.

        True is returned if at least one service has been loaded.
        """
    def __iter__(self) -> Iterator[NotifyBase]:
        """Iterate over the flattened collection of loaded services.

        Configuration containers are not yielded. Instead, each service
        discovered inside them is yielded alongside directly added services.
        """
    def __len__(self) -> int:
        """Return the size of the flattened collection of loaded services.

        Directly added notification plugins each count as one. Configuration
        containers do not count as entries themselves; every service currently
        discovered inside them does. Calling ``len()`` may therefore cause a
        configuration source to be read or refreshed according to its cache
        policy.
        """
