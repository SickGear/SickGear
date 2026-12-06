from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

MOBILEMESSAGE_HTTP_ERROR_MAP: Incomplete
IS_AU_MOBILE: Incomplete
IS_NUMERIC_SENDER: Incomplete
GSM7_PART_SIZE: int
UCS2_PART_SIZE: int

class NotifyMobileMessage(NotifyBase):
    """A wrapper for Mobile Message Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    default_batch_size: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    source: Incomplete
    unicode: Incomplete
    batch: Incomplete
    max_parts: Incomplete
    ref: Incomplete
    targets: Incomplete
    def __init__(self, source: str | None = None, targets: Any | None = None, unicode: bool | None = None, max_parts: Any | None = None, ref: str | None = None, batch: bool | None = None, **kwargs: Any) -> None:
        """Initialize Mobile Message Object."""
    @property
    def body_maxlen(self) -> int:
        """Longest message the configured number of parts allows."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Mobile Message Notification."""
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Return the account and sender values that identify this URL.

        Recipients do not affect the URL identity.
        """
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse a URL into the arguments needed to recreate this object."""
