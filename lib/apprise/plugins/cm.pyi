from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_list as parse_list, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

CM_HTTP_ERROR_MAP: Incomplete
CM_CHANNELS: Incomplete
CM_CHANNEL_DEFAULT: Incomplete
CM_MAX_PARTS: int

class NotifyCM(NotifyBase):
    """A wrapper for CM.com Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    body_maxlen: int
    title_maxlen: int
    default_batch_size: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    source: Incomplete
    batch: Incomplete
    channels: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, source: str | None = None, targets: Any | None = None, channels: Any | None = None, batch: bool | None = None, **kwargs: Any) -> None:
        """Initialize CM.com Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform CM.com Notification."""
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
