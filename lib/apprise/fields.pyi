from .asset import AppriseAsset as AppriseAsset
from .exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from .logger import logger as logger, quiet_logs as quiet_logs
from .manager_plugins import NotificationManager as NotificationManager
from .plugins import details as details
from .url import PrivacyMode as PrivacyMode, URLBase as URLBase
from .utils.parse import GET_SCHEMA_RE as GET_SCHEMA_RE, is_ipaddr as is_ipaddr, parse_bool as parse_bool, quote_path as quote_path
from _typeshed import Incomplete
from typing import Any

N_MGR: Incomplete
TEMPLATE_TOKEN_RE: Incomplete
HOST_DELIMITER_RE: Incomplete

def _service(schema: Any) -> Any | None:
    """Return the plugin ``schema`` names, or ``None`` if unknown or off."""
def _empty(value: Any) -> bool:
    """Return whether a value holds nothing worth keeping."""
def _typed(value: Any, meta: dict[str, Any]) -> Any:
    """Return a value as the type its template entry describes.

    - Lists come back as lists; text is split on commas.
    - ``None`` comes back for anything that is not plain data.
    - A choice a plugin keeps as an Enum (such as ``NotifyFormat.MARKDOWN``)
      comes back as its plain value (``markdown``), the way a URL writes it.
    """
def _fits(name: str, value: Any, info: dict[str, Any]) -> bool:
    """Return whether a field value has the shape its template entry allows.

    - A key/value option is a map of names to plain values.
    - A list is one plain value or a flat list of them.
    - An alias has the shape of the entry (or entries) it stands for.
    - Anything else is one plain value: text, a number or True/False.
    """
def _hidden(value: Any) -> Any:
    """Return a value with its text masked."""
def url_fields(plugin: Any, privacy: bool = False) -> dict[str, Any]:
    """Return a loaded plugin's URL as fields named the way details() does.

    - ``schema`` is always given; empty values are left out.
    - An argument that is only another name for an entry (``alias_of``) is
      folded into that entry, such as ``to`` into ``targets``.
    - Key/value options come back as one map each, such as ``headers``.
    - ``privacy`` masks every entry marked private, and any other text
      that ``url(privacy=True)`` does not show.
    """
def hide_fields(plugin: Any, fields: dict[str, Any]) -> dict[str, Any]:
    """Return a masked copy of the fields url_fields(plugin) gave.

    - The result is what ``url_fields(plugin, privacy=True)`` returns.
    - Entries marked private are always masked.
    - Any other text that ``plugin.url(privacy=True)`` does not show is
      masked too, including entries in lists and key/value maps.
    - ``schema``, numbers and on/off switches are never masked.
    """
def parse_fields(url: str, privacy: bool = False) -> dict[str, Any]:
    """Return the fields a URL holds, even one its service would not load.

    - Useful for showing what was typed so far, such as ``mailto://`` with
      nothing after it.
    - Returns an empty dict when the schema is unknown or disabled, or the
      URL can't be read at all.
    - ``privacy`` masks all text but the schema and values picked from a
      list of choices, since such a URL has no privacy URL to compare to.
    """
def _fields(plugin: Any, results: dict, privacy: bool = False) -> dict[str, Any]:
    """Return parse_url() results as fields named the way details() does."""
def _text(value: Any) -> str:
    """Return a value as it is written in a URL, before quoting."""
def _alias_targets(entry: dict[str, Any]) -> tuple[str, ...]:
    """Return the names referenced by an alias entry."""
def _entry(name: str, info: dict[str, Any]) -> dict[str, Any]:
    """Return a field's metadata."""
def _parsed(plugin: Any, schema: str, options: list[tuple[str, Any]], url: str = '') -> dict[str, Any]:
    """Return what the plugin reads from a URL holding these options.

    - The options are added to ``url`` when one is given, otherwise they
      make up the whole URL. With no options, ``url`` is read as it is.
    """
def _aliased(name: str, value: Any, plugin: Any, schema: str, info: dict[str, Any]) -> dict[str, Any]:
    """Map a field value to its destination names.

    - Direct fields and single aliases map without parsing.
    - The plugin parser resolves aliases with several destinations.
    """
def _as_list(value: Any) -> list[Any]:
    '''Return a value as a list of entries (text is split on commas).

    - A comma inside double quotes is part of its entry, so
      "Doe, Jane" <jane@example.net> stays one recipient.
    '''
def _defaults(plugin: Any) -> dict[str, None]:
    """Return required constructor arguments initialized to ``None``.

    - A plugin may require an argument its URL always provides; giving it
      ``None`` lets the plugin refuse it the usual way instead of Python
      failing on the missing argument.
    """
def fields_to_url(fields: dict[str, Any]) -> str | None:
    """Build a plugin URL from its described fields.

    - Reject unknown schemas, fields, and value shapes.
    - Let the plugin validate and serialize the values.
    - Suppress Apprise validation logs and managed file writes.
    - Return ``None`` when the plugin rejects the values.
    """
def missing_fields(fields: dict[str, Any]) -> list[str]:
    """Return fields missing from the closest matching URL template.

    - Aliases and list members satisfy their shared destination.
    - A field the template can't do without counts, even when it is not
      marked required (see ``needed`` below).
    - A template that fixes a query option (``?mode=oauth2``) is skipped
      when the fields set that option to something else.
    - Fields that fill a template are checked with fields_to_url(). If no
      URL comes of them, the fields of the next closest template of
      another kind are named instead (such as FCM in OAuth2 mode).
    - Return an empty list for unknown or disabled schemas, or complete
      fields.
    """
