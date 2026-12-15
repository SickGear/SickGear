from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

CALLMEMCP_HTTP_ERROR_MAP: Incomplete
IS_CALLME_NUMBER: Incomplete
CALLME_SEPARATORS: Incomplete

class NotifyCallMeMCP(NotifyBase):
    """A wrapper for CallMeMCP Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    body_maxlen: int
    title_maxlen: int
    request_rate_per_sec: float
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    number: Incomplete
    def __init__(self, number: str, **kwargs: Any) -> None:
        """Initialize CallMeMCP Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform CallMeMCP Notification."""
    def _redact(self, content: str | bytes) -> str | bytes:
        """Returns the content with the number masked."""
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
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
