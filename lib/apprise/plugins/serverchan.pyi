from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

SERVERCHAN_MAX_RE: Incomplete
SERVERCHAN_SC3_RE: Incomplete

class NotifyServerChan(NotifyBase):
    """A wrapper for ServerChan Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_sc3_url: str
    notify_max_url: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    _notify_url: Incomplete
    def __init__(self, token: str, **kwargs: Any) -> None:
        """Initialize ServerChan Object."""
    def _resolve_notify_url(self, token: str) -> str:
        """Return the API address for ``token``, picked by its prefix."""
    def _redact(self, content: str | bytes) -> str | bytes:
        """Return ``content`` with the SendKey masked."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform ServerChan Notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to
        substantiate this object."""
