import re
from .logger import logger as logger
from .manager_plugins import NotificationManager as NotificationManager
from .tag import AppriseTag as AppriseTag
from .utils.cwe312 import cwe312_word as cwe312_word
from .utils.parse import parse_list as parse_list, url_assembly as url_assembly
from .utils.template import MAX_RESOLVED_URL_LEN as MAX_RESOLVED_URL_LEN, TEMPLATE_NAME_PATTERN as TEMPLATE_NAME_PATTERN, TemplatePlaceholderMap as TemplatePlaceholderMap, TemplateSchema as TemplateSchema
from _typeshed import Incomplete
from typing import Any

N_MGR: Incomplete
ESCAPED_VAR_RE: Incomplete
MAX_LIST_DEPTH: int
MAX_RESOLVE_CACHE: int
URL_ARGS_CACHE: Incomplete

def _flatten(value: Any, depth: int = 0) -> list | None:
    """Read a nested list, tuple, or set as one list of text members.

    YAML may wrap a service setting in extra lists; the URL needs its members
    together. ``depth`` tracks nesting. Return ``None`` for non-text members
    or when the nesting limit is exceeded.
    """
def _destination(details: dict, arg: str) -> str:
    """Find the service field set by a URL argument or one of its aliases.

    For example, ``smtp=`` in a URL sets the service's ``smtp_host`` field.
    """
def _url_args(plugin: Any) -> dict:
    """Relate each URL argument to the service field it fills.

    YAML may store ``smtp_host`` while its URL uses ``smtp=``. Several
    arguments may share one field, so this lookup also reveals when YAML has
    overridden a URL query value.
    """

class NotifyTemplate:
    """A configuration entry awaiting one or more template values."""
    SECRET_KEYS: Incomplete
    results: Incomplete
    placeholders: Incomplete
    template_schema: Incomplete
    names: Incomplete
    settings: Incomplete
    asset: Incomplete
    entry: Incomplete
    item: Incomplete
    tags: Incomplete
    _cache: Incomplete
    _lock: Incomplete
    def __init__(self, results: dict, placeholders: TemplatePlaceholderMap, schema: TemplateSchema, names: set, settings: dict | None = None, asset: Any = None, entry: int | None = None, item: int | None = None) -> None:
        """Keep one parsed entry ready for its missing template values."""
    @property
    def location(self) -> str:
        """Name the YAML lines this entry was read from."""
    @property
    def schema(self) -> str:
        """Return the notification service schema."""
    @property
    def _plugin(self) -> Any:
        """The service class behind this entry, if we know it."""
    @property
    def service_name(self) -> str | None:
        """Return the friendly service name when the plugin is known."""
    @property
    def enabled(self) -> bool:
        """Report whether the underlying plugin is available."""
    @property
    def retry(self) -> Any:
        """Expose the pending entry's retry setting."""
    @property
    def optional(self) -> Any:
        """Expose whether a failed notification may be ignored."""
    @property
    def template_names(self) -> tuple:
        """The variables this entry needs, in a stable order."""
    @property
    def template_required(self) -> tuple:
        """Names with no default; the call or environment fills them."""
    def url_id(self, *args, **kwargs) -> None:
        """No identifier exists until the real service is built."""
    def _present(self, value: Any, privacy: bool, **kwargs) -> Any:
        """Restore variable names for display and mask nearby real values."""
    def _query_value(self, value: Any, privacy: bool, secret: bool) -> str | None:
        """Render a YAML setting as the text a URL argument carries.

        Every representable setting is included, even without a marker, so the
        URL can recreate the configuration. ``privacy`` masks stored text and
        ``secret`` always masks it, including text around a marker. ``None``
        means the value cannot be carried by a URL argument.
        """
    def _grouped_query(self, privacy: bool, qsd: dict) -> None:
        """Show grouped settings, such as headers, with their URL prefixes.

        A grouped YAML setting replaces matching members already present in
        the URL, following normal configuration precedence. Each stored member
        is then written with the group's URL prefix.
        """
    def _settable(self, key: str) -> bool:
        """Report whether a URL can carry a setting of this name.

        Only options accepted by the service as ordinary URL arguments or
        grouped options are included. Unsupported YAML settings were ignored
        when loaded and would also be ignored when this URL is loaded again.
        """
    def _readable_var(self, match: re.Match) -> str:
        """Turn an escaped ``%24%7BNAME%7D`` back into ``${NAME}``.

        Declared names can be supplied later, while undeclared names remain
        literal. Showing both helps authors spot missing declarations. URL
        parsing decodes the escaped and readable forms the same way.
        """
    def url(self, privacy: bool = False, *args, **kwargs) -> str:
        """Show the pending URL with every unresolved marker in place.

        ``privacy`` masks stored secrets, while ``${NAME}`` stays readable so
        callers can supply the missing values. YAML settings appear under
        the URL arguments that the service actually accepts.
        """
    def __str__(self) -> str:
        """Show a privacy-safe version of the pending URL."""
    def __repr__(self) -> str:
        """Summarize the service and values it still needs."""
    def _cache_key(self, values: dict) -> str:
        """Hash resolved values so cache keys never expose secrets."""
    def resolve(self, values: dict) -> Any:
        """Build the real service using the values handed in.

        Returns the service, or ``None`` after logging why it could not be
        built.
        """
