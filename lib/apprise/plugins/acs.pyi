from .. import exception as exception
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_email as is_email, parse_emails as parse_emails, validate_regex as validate_regex
from ..utils.sanitize import sanitize_payload as sanitize_payload
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

ACS_HTTP_ERROR_MAP: Incomplete
IS_ENDPOINT: Incomplete

class NotifyACS(NotifyBase):
    """A wrapper for Azure Communication Services Email Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_format: Incomplete
    notify_path: str
    attachment_support: bool
    request_rate_per_sec: float
    default_empty_subject: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    from_email: Incomplete
    access_key: Incomplete
    _secret: Incomplete
    endpoint: Incomplete
    names: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    cc: Incomplete
    bcc: Incomplete
    reply_to: Incomplete
    def __init__(self, from_email: str, access_key: str, endpoint: str, targets: Any | None = None, cc: Any | None = None, bcc: Any | None = None, reply_to: Any | None = None, **kwargs: Any) -> None:
        """Initialize Azure Communication Services Email Object."""
    def _parse_list(self, emails: Any | None, label: str) -> set[str]:
        """Validate a list of emails, index any names, and drop bad ones."""
    def _address(self, email: str) -> dict[str, str]:
        """Build an ACS address object."""
    def _sign(self, body: bytes) -> dict[str, str]:
        """Return the HMAC-SHA256 headers ACS needs for this request body."""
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
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: Any | None = None, body_format: NotifyFormat | None = None, **kwargs: Any) -> bool:
        """Perform Azure Communication Services Email Notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
