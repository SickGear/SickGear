from .. import __version__ as __version__
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

ANYPUSH_HTTP_ERROR_MAP: Incomplete

class AnypushPriority:
    """anypush Priority Definitions."""
    LOW: str
    NORMAL: str
    HIGH: str

ANYPUSH_PRIORITIES: Incomplete
ANYPUSH_PRIORITY_MAP: Incomplete

class NotifyAnypush(NotifyBase):
    """A wrapper for anypush Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    priority: Incomplete
    click: Incomplete
    def __init__(self, token: str, priority: str | None = None, click: str | None = None, **kwargs: Any) -> None:
        """Initialize anypush Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform anypush Notification."""
    def _redact(self, content: str | bytes) -> str | bytes:
        """Returns the content with the channel token masked."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """
        Support https://api.anypush.app/h/{token}
        and https://anypush.app/h/{token}
        """
