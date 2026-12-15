from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

KALEYRA_HTTP_ERROR_MAP: Incomplete

class KaleyraRegion:
    """The regions Kaleyra hosts accounts in."""
    IN: str
    SG: str
    EU: str

KALEYRA_REGION_HOSTS: Incomplete
KALEYRA_REGIONS: Incomplete

class KaleyraMessageType:
    """The route types Kaleyra accepts."""
    DEFAULT: str
    TXN: str
    TXND: str
    MKT: str
    OTP: str

KALEYRA_MESSAGE_TYPES: Incomplete

class NotifyKaleyra(NotifyBase):
    """A wrapper for Kaleyra SMS Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    body_maxlen: int
    title_maxlen: int
    default_batch_size: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    sid: Incomplete
    apikey: Incomplete
    sender: Incomplete
    region: Incomplete
    message_type: Incomplete
    template: Incomplete
    flash: Incomplete
    batch: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, sid: str | None = None, apikey: str | None = None, sender: str | None = None, targets: Any | None = None, region: str | None = None, message_type: str | None = None, template: str | None = None, flash: bool | None = None, batch: bool | None = None, **kwargs: Any) -> None:
        """Initialize Kaleyra Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Kaleyra Notification."""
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
