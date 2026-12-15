from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

TELESIGN_HTTP_ERROR_MAP: Incomplete

class TelesignMessageType:
    """The kinds of message Telesign accepts."""
    ARN: str
    OTP: str
    MKT: str

TELESIGN_MESSAGE_TYPES: Incomplete

class NotifyTelesign(NotifyBase):
    """A wrapper for Telesign SMS Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    user: Incomplete
    password: Incomplete
    message_type: Incomplete
    source: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, targets: Any | None = None, source: str | None = None, message_type: str | None = None, **kwargs: Any) -> None:
        """Initialize Telesign Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Telesign Notification."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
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
