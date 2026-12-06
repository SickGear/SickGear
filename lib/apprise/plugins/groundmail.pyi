from .. import exception as exception
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import convert_between as convert_between
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import formataddr as formataddr, is_email as is_email, parse_emails as parse_emails, validate_regex as validate_regex
from ..utils.sanitize import sanitize_payload as sanitize_payload
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

GROUNDMAIL_HTTP_ERROR_MAP: Incomplete

class NotifyGroundmail(NotifyBase):
    """A wrapper for Groundmail Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    attachment_support: bool
    request_rate_per_sec: float
    default_empty_subject: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    cc: Incomplete
    bcc: Incomplete
    reply_to: Incomplete
    names: Incomplete
    from_addr: Incomplete
    def __init__(self, apikey: str, from_addr: str, targets: Any | None = None, cc: Any | None = None, bcc: Any | None = None, reply_to: Any | None = None, **kwargs: Any) -> None:
        """Initialize Notify Groundmail Object."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another similar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: Any | None = None, body_format: str | None = None, **kwargs: Any) -> bool:
        """Perform Groundmail Notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
