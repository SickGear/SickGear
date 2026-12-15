import contextvars
from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..common import APPRISE_MAX_SERVICE_RETRY as APPRISE_MAX_SERVICE_RETRY, APPRISE_MAX_SERVICE_WAIT as APPRISE_MAX_SERVICE_WAIT, NOTIFY_FORMATS as NOTIFY_FORMATS, NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType, OVERFLOW_MODES as OVERFLOW_MODES, OverflowMode as OverflowMode, PersistentStoreMode as PersistentStoreMode
from ..conversion import commonmark_repair_chunk as commonmark_repair_chunk, convert_between as convert_between, split_dialect_chunk as split_dialect_chunk, truncate_dialect_chunk as truncate_dialect_chunk
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..locale import Translatable as Translatable
from ..persistent_store import PersistentStore as PersistentStore
from ..url import URLBase as URLBase
from ..utils.format import smart_split as smart_split
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list
from ..utils.time import zoneinfo as zoneinfo
from _typeshed import Incomplete
from collections.abc import Generator
from datetime import tzinfo
from typing import Any, ClassVar, TypedDict

class RequirementsSpec(TypedDict, total=False):
    """Defines our plugin requirements."""
    packages_required: str | list[str] | None
    packages_recommended: str | list[str] | None
    details: Translatable | None

class _PayloadPrecappedToken:
    """Prove that ``Apprise.notify()`` capped the source before conversion.

    Only this token skips a second cap; truthy values from direct plugin
    callers do not bypass ``payload_max_size``.
    """

_PAYLOAD_PRECAPPED: Incomplete
_delivery_tracker: contextvars.ContextVar[set[tuple[int | None, Any]] | None]
_delivery_memo: contextvars.ContextVar[dict[Any, Any] | None]
_delivery_index: contextvars.ContextVar[int]
_PIECE_DELIVERED: Incomplete

class NotifyBase(URLBase):
    """This is the base class for all notification services."""
    enabled: bool
    @staticmethod
    def runtime_deps():
        """Return a tuple of top-level Python package names that this plugin
        imported as optional runtime dependencies.

        The plugin manager uses this to maintain a reference counter per
        library.  When every plugin that declared a given library is disabled,
        its counter reaches zero and the manager evicts the library from
        `sys.modules`, releasing the associated Python objects from memory.

        Names must be the importable top-level namespace - the same string you
        would pass to `import` - not the pip install name:

            ('paho',)        # paho-mqtt installs as 'paho'
            ('slixmpp',)
            ('cryptography',)

        Submodules are handled automatically; declaring the top-level name is
        sufficient.

        Override this in any plugin that conditionally imports a heavy optional
        library.  Return an empty tuple (the default) when the plugin has no
        optional dependencies that are worth evicting.
        """
    @classmethod
    def enable(self) -> None:
        """Mark this plugin as enabled.

        This is the counterpart to :meth:`disable`.  Calling this restores the
        plugin to an active state so it will be used for notifications again.
        Note that if the plugin's runtime dependencies were evicted from memory
        by the plugin manager, re-enabling will restore the flag but the
        plugin may not function until the process is restarted.
        """
    @classmethod
    def disable(self) -> None:
        """Mark this plugin as disabled.

        The plugin will not be used for notifications.  The plugin manager
        calls this when honouring `APPRISE_DENY_SERVICES` /
        `APPRISE_ALLOW_SERVICES` and uses the result of
        :method:`runtime_deps` to decrement its per-library reference counters,
        potentially evicting unused libraries from `sys.modules`.
        """
    category: str
    requirements: ClassVar[RequirementsSpec]
    service_url: Incomplete
    setup_url: Incomplete
    request_rate_per_sec: float
    image_size: Incomplete
    body_maxlen: int
    title_maxlen: int
    body_max_line_count: int
    persistent_storage: bool
    timezone: Incomplete
    notify_format: Incomplete
    overflow_mode: Incomplete
    storage_mode: Incomplete
    interpret_emojis: bool
    service_retry: int
    service_wait: float
    optional: bool
    attachment_support: bool
    default_html_tag_id: str
    template_args: Incomplete
    overflow_max_display_count_width: int
    overflow_buffer: int
    overflow_display_count_threshold: int
    overflow_display_title_once: Incomplete
    overflow_amalgamate_title: bool
    __tzinfo: Incomplete
    @classmethod
    def __init_subclass__(cls, **kwargs):
        """Automatically wrap any __len__ defined on a subclass so that it
        multiplies its base target count by (retry + 1).

        This ensures every plugin's __len__ reflects the total number of
        transmission attempts (targets * retry-factor) without requiring
        each plugin to be updated individually.
        """
    retry: Incomplete
    wait: Incomplete
    __store: Incomplete
    _format_override: NotifyFormat | None
    def __init__(self, **kwargs) -> None:
        """Initialize some general configuration that will keep things
        consistent when working with the notifiers that will inherit this
        class."""
    def image_url(self, notify_type: NotifyType, image_size: NotifyImageSize | None = None, logo: bool = False, extension: str | None = None) -> str | None:
        """Returns Image URL if possible."""
    def image_path(self, notify_type: NotifyType, extension: str | None = None) -> str | None:
        """Returns the path of the image if it can."""
    def image_raw(self, notify_type: NotifyType, extension: str | None = None) -> bytes | None:
        """Returns the raw image if it can."""
    def color(self, notify_type: NotifyType, color_type: type | None = None) -> str | int | tuple[int, int, int]:
        """Returns the html color (hex code) associated with the
        notify_type."""
    def ascii(self, notify_type: NotifyType) -> str:
        """Returns the ascii characters associated with the notify_type."""
    def _formats(self) -> tuple[NotifyFormat, ...]:
        """Supported notify formats as a tuple.

        ``notify_format`` accepts one format or a list. The first entry is the
        default when no override or input format matches.
        """
    def resolve_format(self, body_format: str | NotifyFormat | None = None) -> NotifyFormat:
        """Resolve which format this send should actually render as.

        Resolution order:
        - A single-format plugin always uses its one declared format.
        - A multi-format plugin honors an explicit ?format= override,
          when that override is one of its declared formats.
        - Otherwise, if the caller's body_format matches a declared
          format, align to it directly (no conversion needed).
        - Otherwise, fall back to the plugin's default, formats[0].
        """
    def is_delivered(self, key: Any, per_message: bool = False) -> bool:
        """Return whether ``key`` accepted the current message piece.

        Use a stable target identifier, such as a phone number, room ID,
        token, or email address. This always returns ``False`` when retries
        are disabled. Pair it with :meth:`mark_delivered`::

            for target in self.targets:
                if self.is_delivered(target):
                    continue

                if self._post(target, body):
                    self.mark_delivered(target)

        A long message is delivered in pieces, and each piece is tracked on
        its own. Set ``per_message`` for something sent once for the whole
        notification, such as an icon, so it is not repeated for every
        piece.
        """
    def mark_delivered(self, key: Any, per_message: bool = False) -> None:
        """Record a successful target for the current message piece.

        Call this only after the target accepts the message. A later retry
        can then skip it. See :meth:`is_delivered` for an example.

        Set ``per_message`` for something that belongs to the whole
        notification rather than one piece of it.
        """
    def remember(self, key: Any, value: Any, per_message: bool = False) -> None:
        """Keep ``value`` available to later attempts of this notification.

        Values expire with the notification and are separate for each split
        piece. Set ``per_message`` to share one value across all pieces. With
        retries off, nothing is stored.
        """
    def recall(self, key: Any, default: Any = None, per_message: bool = False) -> Any:
        """Return what :meth:`remember` stored, else ``default``.

        An earlier attempt of this same notification is the only thing
        that can have stored it. Pass the same ``per_message`` that
        :meth:`remember` was given.
        """
    @staticmethod
    def _slot(key: Any, per_message: bool) -> tuple[int | None, Any]:
        """Return the entry ``key`` is recorded under.

        Split-message pieces use separate slots. ``per_message`` instead
        shares one slot across the notification. Including the type keeps
        look-alike values distinct, while ``repr`` supports container keys.
        """
    def _timed_send(self, **kwargs: Any) -> bool:
        """Send one prepared call and log its duration at DEBUG.

        Prefer a format-specific sender when available, otherwise use send().
        """
    def notify(self, *args: Any, **kwargs: Any) -> bool:
        """Performs notification."""
    async def async_notify(self, *args: Any, **kwargs: Any) -> bool:
        """Performs notification for asynchronous callers."""
    def _build_send_calls(self, body: str | None = None, title: str | None = None, notify_type: str | NotifyType = ..., overflow: str | OverflowMode | None = None, attach: list[str] | AppriseAttachment | None = None, body_format: str | NotifyFormat | None = None, body_passthrough: bool | None = None, _payload_precapped: object = None, **kwargs: Any) -> Generator[dict[str, Any], None, None]:
        """Prepare the arguments for each ``send()`` call.

        Parameters:
          - ``body`` and ``title`` provide the message content.
          - ``notify_type`` identifies the message severity.
          - ``overflow`` controls upstream, truncation, or splitting.
          - ``attach`` supplies one or more attachments.
          - ``body_format`` identifies the source or resolved format.
          - ``body_passthrough`` preserves content with no declared format.
          - ``_payload_precapped`` confirms Apprise already applied its cap.
          - Extra keyword arguments are accepted for caller compatibility.

        Yields one mapping per final ``send()`` call, including its zero-based
        ``index`` and the total number of calls.
        """
    def _enforce_payload_cap(self, title: str, body: str) -> tuple[str, str]:
        """Apply the asset's payload_max_size to a title and body.

        Returns the (possibly trimmed) title and body, logging a warning
        when anything was removed.
        """
    def _attachment_send_index(self, total: int) -> int:
        """Return the flat call index that should carry an attachment.

        The default is the first call. Plugins may use ``total`` to select a
        later call when their delivery order requires it.
        """
    def _apply_overflow(self, body: str | None, title: str | None = None, overflow: str | OverflowMode | None = None, body_format: NotifyFormat | None = None, body_passthrough: bool | None = None, _payload_precapped: object = None) -> list[dict[str, str]]:
        """Apply upstream, truncation, or split overflow rules.

        The title may be merged into the body when the service has no title
        field. ``body_format`` guides splitting and Markdown repair, while
        ``body_passthrough`` skips format conversion for an undeclared source.

        Returns one or more independently deliverable title/body mappings:
            [
                {
                    title: 'the title goes here',
                    body: 'the message body goes here',
                },
                {
                    title: 'the title goes here',
                    body: 'the continued message body goes here',
                },
            ]
        """
    def _apply_dialect_overflow(self, chunk: dict[str, str], overflow: str | OverflowMode, body_format: NotifyFormat | None, body_passthrough: bool) -> list[dict[str, str]]:
        """Re-split or re-truncate one chunk after ``dialect_convert()``.

        Passthrough bodies and plugins without an override remain unchanged.
        The first piece keeps its title. Later pieces keep it only when the
        source chunk requested a repeated title.
        """
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Convert one chunk to the service's final markup dialect.

        Keep overrides stateless, accept ``*args, **kwargs``, and return
        unsupported formats unchanged. The framework reapplies size limits.
        """
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Should preform the actual notification itself."""
    def __len__(self) -> int:
        """Returns the number of HTTP requests this instance will make,
        factoring in the configured retry count.

        Subclasses that override this are automatically wrapped by
        __init_subclass__ to apply the same retry multiplier, so they
        should return their raw target count without worrying about retry.
        """
    def url_parameters(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """Provides a default set of parameters to work with.

        This can greatly simplify URL construction in the acommpanied url()
        function in all defined plugin services.
        """
    def url_fields(self, privacy: bool = False) -> dict[str, Any]:
        """Return this URL as fields named the way details() lists them.

        ``apprise.fields.fields_to_url()`` turns them back into a URL.
        """
    @staticmethod
    def parse_url(url: str, verify_host: bool = True, plus_to_space: bool = False) -> dict[str, Any] | None:
        """Parses the URL and returns it broken apart into a dictionary.

        This is very specific and customized for Apprise.

        In addition to the fields extracted by URLBase.parse_url(), this
        method extracts the NotifyBase-level query-string parameters:
        ``format``, ``overflow``, ``emojis``, ``tz``, ``store``, ``retry``,
        ``wait``, and ``optional``.  The extracted values are placed
        directly in the returned results dict under their respective keys,
        ready to be consumed by NotifyBase.__init__() (or a subclass).
        Child classes should call this method via ``super()`` and then
        layer their own parameter extraction on top of the returned dict.

        Args:
            url (str): The URL you want to fully parse.
            verify_host (:obj:`bool`, optional): a flag kept with the parsed
                 URL which some child classes will later use to verify SSL
                 keys (if SSL transactions take place).  Unless under very
                 specific circumstances, it is strongly recomended that
                 you leave this default value set to True.

        Returns:
            A dictionary is returned containing the URL fully parsed if
            successful, otherwise None is returned.
        """
    @staticmethod
    def parse_url_options(results: dict[str, Any]) -> dict[str, Any]:
        '''Apply the query string options every notification supports.

        This reads ``format``, ``overflow``, ``emojis``, ``tz``, ``store``,
        ``retry``, ``wait`` and ``optional`` from ``results["qsd"]``.
        '''
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """This is a base class that can be optionally over-ridden by child
        classes who can build their Apprise URL based on the one provided by
        the notification service they choose to use.

        The intent of this is to make Apprise a little more userfriendly to
        people who aren't familiar with constructing URLs and wish to use the
        ones that were just provied by their notification serivice that they're
        using.

        This function will return None if the passed in URL can't be matched as
        belonging to the notification service. Otherwise this function should
        return the same set of results that parse_url() does.
        """
    @property
    def store(self):
        """Returns a pointer to our persistent store for use.

        The best use cases are:
         self.store.get('key')
         self.store.set('key', 'value')
         self.store.delete('key1', 'key2', ...)

        You can also access the keys this way:
         self.store['key']

        And clear them:
         del self.store['key']
        """
    def flush_store(self) -> None:
        """Write this service's persistent store to disk if it was used."""
    @property
    def tzinfo(self) -> tzinfo:
        """Returns our tzinfo file associated with this plugin if set
        otherwise the default timezone is returned.
        """
