from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

NOTIFY_MACOSX_VERSIONS: Incomplete
NOTIFY_MACOSX_DEFAULT_VERSION: int
NOTIFY_MACOSX_PROBE_TIMEOUT: float
NOTIFY_MACOSX_SEND_TIMEOUT: float
NOTIFY_MACOSX_VERSION_RE: Incomplete
MACOSX_EXIT_CODE_MAP: Incomplete
NOTIFY_MACOSX_SUPPORT_ENABLED: bool
major: Incomplete
minor: Incomplete

class NotifyMacOSX(NotifyBase):
    """Send macOS notifications through terminal-notifier.

    Source: https://github.com/julienXX/terminal-notifier
    """
    enabled = NOTIFY_MACOSX_SUPPORT_ENABLED
    requirements: Incomplete
    service_name: Incomplete
    service_url: str
    protocol: str
    setup_url: str
    image_size: Incomplete
    request_rate_per_sec: int
    body_max_line_count: int
    url_identifier: bool
    notify_paths: Incomplete
    templates: Incomplete
    template_args: Incomplete
    include_image: Incomplete
    notify_path: Incomplete
    click: Incomplete
    sound: Incomplete
    sender: Incomplete
    version: Incomplete
    __detected_version: Incomplete
    def __init__(self, sound: str | None = None, include_image: bool = True, click: str | None = None, sender: str | None = None, version: str | int | None = None, **kwargs: Any) -> None:
        """Initialize MacOSX Object."""
    @property
    def tn_version(self) -> int:
        """Return the selected or detected terminal-notifier major version.

        Automatic detection runs only once per instance.
        """
    def __probe_version(self) -> int:
        """Detect the installed version with `-version`.

        Fall back to the current supported release when detection fails.
        """
    @staticmethod
    def escape(value: str) -> str:
        """Escape a value so terminal-notifier reads it as plain text.

        A leading backslash prevents its settings parser from mistaking the
        value for structured data. terminal-notifier removes the backslash.
        """
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform MacOSX Notification."""
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse a macosx:// URL and its optional query parameters."""
