from . import common as common
from .asset import AppriseAsset as AppriseAsset
from .config.base import ConfigBase as ConfigBase
from .logger import logger as logger
from .manager_config import ConfigurationManager as ConfigurationManager
from .plugins.base import NotifyBase as NotifyBase
from .url import URLBase as URLBase
from .utils.cwe312 import cwe312_loggable as cwe312_loggable
from .utils.logic import is_exclusive_match as is_exclusive_match
from .utils.parse import GET_SCHEMA_RE as GET_SCHEMA_RE, parse_list as parse_list
from _typeshed import Incomplete
from collections.abc import Sequence, Set as AbstractSet
from typing import Any

C_MGR: Incomplete

class AppriseConfig:
    """Manage the configuration sources from which services are discovered.

    Apprise supports a simple text format containing service URLs and a richer
    YAML format. Sources may be local files, remote URLs, in-memory content, or
    any other registered configuration plugin.

    See https://appriseit.com/getting-started/configuration/ for the supported
    file formats and examples.
    """
    configs: Incomplete
    asset: Incomplete
    cache: Incomplete
    recursion: Incomplete
    insecure_includes: Incomplete
    def __init__(self, paths: str | ConfigBase | Sequence[str | ConfigBase] | AbstractSet[str | ConfigBase] | None = None, asset: AppriseAsset | None = None, cache: bool | int = True, recursion: int = 0, insecure_includes: bool = False, **kwargs: Any) -> None:
        """Initialize the manager and optionally add configuration sources.

        ``paths`` may be one source string or a list of source strings. A
        source can be an explicit configuration URL such as ``file://`` or
        ``https://``; a path without a scheme is treated as a local file. If
        ``paths`` is omitted, the manager starts empty. Default configuration
        locations are selected by higher-level callers such as the CLI, not by
        this class.

        ``asset`` is shared with configuration plugins and with the services
        they create. ``cache`` controls whether a source is read again: true
        retains parsed results, false reloads on each request, and an integer
        gives the cache lifetime in seconds. Caching matters most for remote
        sources, where reloading requires another network request.

        ``recursion`` is the number of nested ``include`` levels to follow.
        Zero disables includes, one loads sources named by the top-level
        configuration, and larger values allow the included sources to include
        others. Keep this value low when loading content you do not control.

        Configuration plugins declare whether they may be included from other
        source types. In strict mode, a local ``file://`` source may include
        another local file, but a remote ``http://`` or ``https://`` source may
        not reach into the local filesystem. ``insecure_includes=True`` relaxes
        this strict same-type boundary; it does not override sources that
        prohibit inclusion entirely. This option is also required when trusted
        in-memory configuration must include local files.

        See https://appriseit.com/getting-started/configuration/ for the
        configuration syntax and include examples.
        """
    def add(self, configs: str | ConfigBase | Sequence[str | ConfigBase] | AbstractSet[str | ConfigBase], asset: AppriseAsset | None = None, tag: str | Sequence[str] | AbstractSet[str] | None = None, cache: bool | int = True, recursion: int | None = None, insecure_includes: bool | None = None) -> bool:
        """Add one or more configuration sources to the manager.

        ``configs`` accepts a source string, an instantiated
        :class:`ConfigBase`, or a collection containing either. Strings without
        a URL scheme are treated as local file paths. ``tag`` is attached to
        newly created configuration sources and can later select which sources
        :meth:`services` reads; it does not tag each service found inside.

        ``asset``, ``cache``, ``recursion``, and ``insecure_includes`` are
        passed to sources created from strings. ``asset``, ``recursion``, and
        ``insecure_includes`` fall back to this manager's values when omitted.
        An already instantiated :class:`ConfigBase` retains all of its own
        settings because it is stored directly.

        The cache setting may be true to retain parsed results, false to reload
        whenever services are requested, or a non-negative integer cache
        lifetime in seconds. ``recursion`` limits nested ``include`` entries.
        ``insecure_includes`` relaxes strict cross-source inclusion rules; use
        it only for trusted configuration.

        The return value is true only when every supplied item was accepted.
        Valid sources remain loaded when another item in the same collection
        is invalid.
        """
    def add_config(self, content: str, asset: AppriseAsset | None = None, tag: str | Sequence[str] | AbstractSet[str] | None = None, format: str | None = None, recursion: int | None = None, insecure_includes: bool | None = None) -> bool:
        """Add raw configuration text as an in-memory source.

        The content exists only for the lifetime of the resulting in-memory
        configuration object. Set ``format`` to ``yaml`` or ``text`` when it is
        known; otherwise Apprise detects the format. The method returns false
        when ``content`` is not a string or its format cannot be determined.

        ``asset`` is passed to services created from the content, while ``tag``
        labels the in-memory configuration source for filtering by
        :meth:`services`. ``recursion`` and ``insecure_includes`` fall back to
        this manager's defaults when omitted. Enable insecure includes only
        when trusted in-memory content must include a source, such as a local
        ``file://`` configuration, that the normal security boundary rejects.
        """
    def services(self, tag: Any = ..., match_always: bool = True, *args: Any, **kwargs: Any) -> list[NotifyBase]:
        """Read matching configuration sources and return their services.

        ``tag`` is matched against tags on the configuration sources
        themselves, not tags on the services defined inside those sources.
        This lets a caller choose which files or remote locations to poll.
        Top-level tag entries are alternatives (OR), while nested collections
        are intersections (AND).

        When ``match_always`` is true, configuration sources carrying the
        reserved ``always`` tag are read even if the requested filter would not
        otherwise select them. Each matching source applies its own cache,
        recursion, and include-security policy as it builds the returned list.
        """
    @staticmethod
    def instantiate(url: str, asset: AppriseAsset | None = None, tag: str | Sequence[str] | AbstractSet[str] | None = None, cache: bool | int | None = None, recursion: int = 0, insecure_includes: bool = False, suppress_exceptions: bool = True) -> ConfigBase | None:
        """Returns the instance of a instantiated configuration plugin based on
        the provided Config URL.

        If the url fails to be parsed, then None is returned.
        """
    def clear(self) -> None:
        """Empties our configuration list."""
    def service_pop(self, index: int) -> NotifyBase:
        """Remove and return a service from the flattened configuration view.

        The configuration sources remain loaded. ``index`` addresses the
        services discovered across them as one continuous sequence, and an
        out-of-range index raises :class:`IndexError`.
        """
    def pop(self, index: int = -1) -> ConfigBase:
        """Removes an indexed Apprise Configuration from the stack and returns
        it.

        By default, the last element is removed from the list
        """
    def __getitem__(self, index: int) -> ConfigBase:
        """Returns the indexed config entry of a loaded apprise
        configuration."""
    def __bool__(self) -> bool:
        """Allows the Apprise object to be wrapped in an 'if statement'.

        True is returned if at least one service has been loaded.
        """
    def __iter__(self) -> Iterator[ConfigBase]:
        """Returns an iterator to our config list."""
    def __len__(self) -> int:
        """Returns the number of config entries loaded."""
