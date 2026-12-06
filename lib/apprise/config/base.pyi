from .. import common as common, plugins as plugins
from ..asset import AppriseAsset as AppriseAsset
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, AppriseInvalidData as AppriseInvalidData, AppriseTemplateError as AppriseTemplateError
from ..locale import AppriseLocale as AppriseLocale
from ..logger import logging as logging
from ..manager_config import ConfigurationManager as ConfigurationManager
from ..manager_plugins import NotificationManager as NotificationManager
from ..tag import AppriseTag as AppriseTag
from ..template import NotifyTemplate as NotifyTemplate
from ..url import URLBase as URLBase, URL_TOKEN_ALIASES as URL_TOKEN_ALIASES
from ..utils.cwe312 import cwe312_loggable as cwe312_loggable
from ..utils.parse import GET_SCHEMA_RE as GET_SCHEMA_RE, QSD_FULL_MODE_KEYS as QSD_FULL_MODE_KEYS, parse_bool as parse_bool, parse_list as parse_list, parse_urls as parse_urls
from ..utils.template import TemplatePlaceholderMap as TemplatePlaceholderMap, TemplateSchema as TemplateSchema
from ..utils.time import zoneinfo as zoneinfo
from ..utils.yaml import YAML_DEPTH_MAX as YAML_DEPTH_MAX, YAML_EXPANDED_MAX as YAML_EXPANDED_MAX, YAML_REAPPLY_SKIP as YAML_REAPPLY_SKIP, dropped_template as dropped_template, expanded_size as expanded_size, template_in_schema as template_in_schema, template_references as template_references, templated_tag as templated_tag
from _typeshed import Incomplete

VALID_TOKEN: Incomplete
N_MGR: Incomplete
C_MGR: Incomplete

class ConfigBase(URLBase):
    """This is the base class for all supported configuration sources."""
    encoding: str
    default_config_format: Incomplete
    config_format: Incomplete
    max_buffer_size: int
    max_group_memberships: int
    allow_cross_includes: Incomplete
    config_path: Incomplete
    _cached_time: Incomplete
    _cached_services: Incomplete
    recursion: Incomplete
    insecure_includes: Incomplete
    cache: Incomplete
    def __init__(self, cache: bool | int = True, recursion: int = 0, insecure_includes: bool = False, **kwargs: object) -> None:
        """Initialize behavior shared by all configuration plugins.

        ``cache=True`` retains parsed services after the first read.
        ``cache=False`` reads and parses the source whenever :meth:`services`
        is called, and a non-negative integer retains results for that many
        seconds. Reloading is especially significant for an ``http://`` or
        ``https://`` source because it performs another network request.

        ``recursion`` controls how many levels of ``include`` entries are
        followed. Zero ignores all includes; one reads sources included by this
        source; two also follows includes found in those child sources, and so
        on. A low limit protects against unexpectedly large or circular trees.

        Each configuration plugin declares an
        :class:`~apprise.common.ContentIncludeMode`. ``ALWAYS`` sources may be
        included normally, ``NEVER`` sources cannot be included, and ``STRICT``
        sources may only be included by a compatible source type. For example,
        a local ``file://`` configuration can include another local file, but
        an ``http://`` configuration cannot include a local file.
        ``insecure_includes=True`` relaxes the ``STRICT`` compatibility check,
        effectively treating strict sources as always includable; it never
        overrides ``NEVER``. This is useful when trusted in-memory content must
        include a local file, but it should not be enabled for untrusted input.

        Additional keyword arguments are handled by :class:`URLBase`. The
        optional ``encoding`` and ``format`` values select the source encoding
        and force ``text`` or ``yaml`` parsing respectively.
        """
    def services(self, asset: AppriseAsset | None = None, **kwargs: object) -> list[plugins.NotifyBase]:
        """Read, parse, and return all services defined by this source.

        A valid cache is returned immediately. Otherwise :meth:`read` obtains
        the raw text, the selected text or YAML parser creates service plugins,
        and any permitted ``include`` entries are loaded recursively. Included
        services are appended to the direct services in the returned list.

        ``asset`` overrides the source's asset for newly parsed services and is
        propagated to included sources. A read failure or source with no
        usable content returns an empty list. The result becomes this object's
        mutable cache; methods such as ``len()``, iteration, indexing, and
        :meth:`pop` all operate on that same list.
        """
    def read(self) -> str | None:
        """This object should be implimented by the child classes."""
    def expired(self) -> bool:
        """Simply returns True if the configuration should be considered as
        expired or False if content should be retrieved."""
    @staticmethod
    def __tag_group_lookup(group_tags: dict[str, set[str]]):
        """Return a function that lists the groups a service's tags reach.

        - A tag belongs to every group that lists it, then to every group
          that lists one of those groups, and so on.
        - Groups may list each other in a loop (a=b and b=a).
        - Only plain tags count; a service tagged with a group's name does
          not join the groups that list that group.
        - It returns None once all services together have been added to
          more than ``max_group_memberships`` groups.

        Example: with ``a=x,b`` and ``b=y``, the tags ``{y}`` reach the
        groups ``{a, b}``.
        """
    @staticmethod
    def parse_url(url: str, verify_host: bool = True) -> dict[str, object] | None:
        """Parses the URL and returns it broken apart into a dictionary.

        This is very specific and customized for Apprise.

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
    def detect_config_format(content: str, **kwargs: object) -> common.ConfigFormat | None:
        """Takes the specified content and attempts to detect the format type.

        The function returns the actual format type if detected, otherwise it
        returns None
        """
    @staticmethod
    def config_parse(content: str, asset: AppriseAsset | None = None, config_format: str | common.ConfigFormat | None = None, **kwargs: object) -> tuple[list[object], list[str]]:
        """Takes the specified config content and loads it based on the
        specified config_format.

        If a format isn't specified, then it is auto detected.
        """
    @staticmethod
    def config_parse_text(content: str, asset: AppriseAsset | None = None) -> tuple[list[object], list[str]]:
        """Parse the specified content as though it were a simple text file
        only containing a list of URLs.

        Return a tuple that looks like (services, configs) where:
          - services contains a list of loaded notification plugins
          - configs contains a list of additional configuration files
            referenced.

        You may also optionally associate an asset with the notification.

        The file syntax is:

            #
            # pound/hashtag allow for line comments
            #
            # One or more tags can be idenified using comma's (,) to separate
            # them.
            <Tag(s)>=<URL>

            # Or you can use this format (no tags associated)
            <URL>

            # you can also use the keyword 'include' and identify a
            # configuration location (like this file) which will be included
            # as additional configuration entries when loaded.
            include <ConfigURL>

            # Assign tag contents to a group identifier
            <Group(s)>=<Tag(s)>
        """
    @staticmethod
    def config_parse_yaml(content: str, asset: AppriseAsset | None = None) -> tuple[list[object], list[str]]:
        """Parse the specified content as though it were a yaml file
        specifically formatted for Apprise.

        Return a tuple that looks like (services, configs) where:
          - services contains a list of loaded notification plugins
          - configs contains a list of additional configuration files
            referenced.

        You may optionally associate an asset with the notification.
        """
    def pop(self, index: int = -1) -> object:
        """Removes an indexed Notification Service from the stack and returns
        it.

        By default, the last element of the list is removed.
        """
    def clear_cache(self) -> None:
        """Cleans cache"""
    @staticmethod
    def _special_token_handler(schema: str, tokens: dict[str, object]) -> dict[str, object]:
        """Normalize YAML keys before constructing a notification plugin.

        Applies common aliases, collects prefixed template values, and maps
        plugin argument or URL-token names to constructor arguments.
        """
    def __getitem__(self, index: int) -> object:
        """Return the cached service at ``index``, loading it if necessary."""
    def __iter__(self) -> object:
        """Iterate over cached services, loading the source if necessary."""
    def __len__(self) -> int:
        """Return the number of parsed services, loading when necessary.

        The configuration source itself is not counted. Services obtained from
        permitted nested includes are included in the total.
        """
    def __bool__(self) -> bool:
        """Allows the Apprise object to be wrapped in an 'if statement'.

        True is returned if our content was downloaded correctly.
        """
