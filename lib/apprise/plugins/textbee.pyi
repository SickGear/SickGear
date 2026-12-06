from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

TEXTBEE_HTTP_ERROR_MAP: Incomplete
TEXTBEE_STATUS_NAMES: Incomplete
IS_INTERNATIONAL: Incomplete
IS_TEXTBEE_HOST: Incomplete
TEXTBEE_DELAY_DURATION: Incomplete
TEXTBEE_DELAY_TIME: Incomplete

class NotifyTextbee(NotifyBase):
    """A wrapper for textbee Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    request_rate_per_sec: float
    default_batch_size: int
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    device: Incomplete
    sim: Incomplete
    delay: Incomplete
    delay_duration: Incomplete
    delay_time: Incomplete
    batch: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey: str | None = None, targets: Any | None = None, device: str | None = None, sim: Any | None = None, delay: str | None = None, batch: bool | None = None, **kwargs: Any) -> None:
        """Initialize textbee Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform textbee Notification."""
    def _scheduled_at(self) -> str | None:
        """Return the time ?delay= asks textbee to send at, in UTC, or
        ``None`` when its fixed time has already passed."""
    def _send(self, payload: dict[str, Any], idempotency_key: str) -> tuple[bool, dict[str, Any]]:
        """POST ``payload`` to textbee and return whether it was accepted,
        with the details it gave."""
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
