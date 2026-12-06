from .common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from .exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, AppriseInvalidData as AppriseInvalidData
from .locale import AppriseLocale as AppriseLocale
from .manager_plugins import NotificationManager as NotificationManager
from .utils.time import zoneinfo as zoneinfo
from _typeshed import Incomplete
from collections.abc import Sequence
from datetime import tzinfo
from typing import Any

N_MGR: Incomplete

class AppriseAsset:
    """Provide shared application settings, paths, and delivery limits.

    Private attributes are excluded from configuration. Callers use their
    public constructor arguments; ``_uid`` and ``_recursion`` remain internal
    compatibility exceptions.
    """
    app_id: str
    app_desc: str
    app_url: str
    html_notify_map: Incomplete
    default_html_color: str
    ascii_notify_map: Incomplete
    default_ascii_chars: str
    default_extension: str
    default_image_size: Incomplete
    theme: str
    image_url_mask: str
    image_url_logo: str
    _image_path_mask: Incomplete
    body_format: Incomplete
    async_mode: bool
    interpret_emojis: Incomplete
    interpret_escapes: bool
    default_service_retry: int
    default_service_wait: float
    abort_on_chain_failure: bool
    encoding: str
    pgp_autogen: bool
    pem_autogen: bool
    http_redirects: bool
    _secure_logging: bool
    __plugin_paths: Incomplete
    __storage_path: Incomplete
    __storage_salt: bytes
    __storage_idlen: int
    __storage_mode: Incomplete
    _recursion: int
    _uid: Incomplete
    _KWARGS_INTERNAL_ALLOWLIST: Incomplete
    _language: Incomplete
    _tzinfo: Incomplete
    _service_timeout: float
    _payload_max_size: int
    _payload_buffer_threshold: int
    _payload_min_buffer: int
    _result_log_memory_size: int
    _result_log_disk_size: int
    _allow_templates: bool
    def __init__(self, plugin_paths: Sequence[str] | None = None, storage_path: str | None = None, storage_mode: str | PersistentStoreMode | None = None, storage_salt: str | bytes | None = None, storage_idlen: int | None = None, timezone: str | tzinfo | None = None, language: str | None = None, service_timeout: int | float | None = None, payload_max_size: int | None = None, allow_templates: bool | None = None, secure_logging: bool | None = None, image_path_mask: str | bool | None = None, payload_buffer_threshold: int | None = None, payload_min_buffer: int | None = None, result_log_memory_size: int | None = None, result_log_disk_size: int | None = None, **kwargs: Any) -> None:
        """Initialize shared settings and delivery limits.

        ``language`` accepts codes such as ``en``, ``en-CA``, or ``en_CA``.
        ``None`` uses the detected system language.
        Zero disables ``service_timeout`` and ``payload_max_size``.
        ``payload_buffer_threshold`` and ``payload_min_buffer`` control how a
        capped payload is shared between title and body; see
        ``enforce_payload_max_size()``. Result logs use disk after their memory
        allowance; a zero disk size keeps them in memory. ``None`` keeps each
        class default.
        """
    def enforce_payload_max_size(self, title: str, body: str) -> tuple[str, str]:
        """Apply the configured input cap to ``title`` and ``body``.

        Checked in order, the first match decides the split:

        1. An absent side never competes for room: an empty title leaves
           the whole cap for the body, and vice versa.
        2. A short side (length <= ``payload_buffer_threshold``) is shown
           whole if the other side can still keep at least
           ``payload_min_buffer`` characters (or its own full length, if
           shorter) out of what remains. This is checked for the title
           first, then the body.
        3. Otherwise, title and body share the cap in proportion to their
           original lengths. When the cap allows, each nonempty side keeps
           at least one character.

        Very small caps may produce short fragments, but proportional sharing
        avoids dropping one side when space is available for both.
        """
    def color(self, notify_type: NotifyType, color_type: type | None = None) -> str | int | tuple[int, int, int]:
        """Returns an HTML mapped color based on passed in notify type.

        if color_type is:
           None    then a standard hex string is returned as
                   a string format ('#000000').

           int     then the integer representation is returned
           tuple   then the the red, green, blue is returned in a tuple
        """
    def ascii(self, notify_type: NotifyType) -> str:
        """Returns an ascii representation based on passed in notify type."""
    def image_url(self, notify_type: NotifyType, image_size: NotifyImageSize | None = None, logo: bool = False, extension: str | None = None) -> str | None:
        """Apply our mask to our image URL.

        if logo is set to True, then the logo_url is used instead
        """
    def image_path(self, notify_type: NotifyType, image_size: NotifyImageSize, must_exist: bool = True, extension: str | None = None) -> str | None:
        """Apply our mask to our image file path."""
    def image_raw(self, notify_type: NotifyType, image_size: NotifyImageSize, extension: str | None = None) -> bytes | None:
        """Returns the raw image if it can (otherwise the function returns
        None)"""
    def details(self) -> dict[str, str]:
        """Returns the details associated with the AppriseAsset object."""
    @staticmethod
    def hex_to_rgb(value: str) -> tuple[int, int, int]:
        """Takes a hex string (such as #00ff00) and returns a tuple in the form
        of (red, green, blue)

        eg: #00ff00 becomes : (0, 65535, 0)
        """
    @staticmethod
    def hex_to_int(value: str) -> int:
        """Takes a hex string (such as #00ff00) and returns its integer
        equivalent.

        eg: #00000f becomes : 15
        """
    @staticmethod
    def clean_theme(value: Any) -> str:
        """Return ``value`` as a theme folder name.

        Raises AppriseInvalidData when it could lead to another folder.
        """
    @staticmethod
    def clean_default_extension(value: Any) -> str:
        """Return ``value`` as a file extension.

        Raises AppriseInvalidData when it would add folders to a file name.
        """
    @property
    def plugin_paths(self) -> Sequence[str]:
        """Return the plugin paths defined."""
    @property
    def storage_path(self) -> str | None:
        """Return the persistent storage path defined."""
    @property
    def storage_mode(self) -> PersistentStoreMode:
        """Return the persistent storage mode defined."""
    @property
    def storage_salt(self) -> bytes:
        """Return the provided namespace salt; this is always of type bytes."""
    @property
    def storage_idlen(self) -> int:
        """Return the persistent storage id length."""
    @property
    def allow_templates(self) -> bool:
        """Return whether a YAML configuration may use template variables."""
    @property
    def secure_logging(self) -> bool:
        """Return whether secrets are hidden in log output."""
    @property
    def image_path_mask(self) -> str | bool:
        """Return the local icon path mask, or False when icons are off."""
    @property
    def result_log_memory_size(self) -> int:
        """Return the result-log memory allowance in bytes."""
    @property
    def result_log_disk_size(self) -> int:
        """Return the result-log disk allowance in bytes."""
    @property
    def tzinfo(self) -> tzinfo:
        """Return the timezone object"""
    @property
    def language(self) -> str | None:
        """Return the language, or None when the system one is used."""
