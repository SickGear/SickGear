from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

NEXTMSG_ESCAPE_RE: Incomplete
NEXTMSG_ESCAPES: str
NEXTMSG_HTTP_ERROR_MAP: Incomplete

class NotifyNextMsg(NotifyBase):
    """A wrapper for NextMsg Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    body_maxlen: int
    title_maxlen: int
    overflow_amalgamate_title: bool
    overflow_buffer: int
    request_rate_per_sec: float
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey: str, targets: str | list[str] | None = None, **kwargs: Any) -> None:
        """Initialize NextMsg Object."""
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Drop the Markdown escapes NextMsg would show as backslashes."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform NextMsg Notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """
        Support:
           https://api.nextmsg.app/p/{key}
           https://api.nextmsg.app/p/{key}?channel={channel}
        """
