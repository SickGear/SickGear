from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

OPUSH_KEY_RE: str
IS_DEVICE: Incomplete
IS_CHANNEL: Incomplete
OPUSH_HTTP_ERROR_MAP: Incomplete

class OpushLevel:
    """Interruption levels supported by Opush."""
    ACTIVE: str
    TIME_SENSITIVE: str
    PASSIVE: str
    CRITICAL: str

OPUSH_LEVELS: Incomplete

class NotifyOpush(NotifyBase):
    """A wrapper for Opush Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    image_size: Incomplete
    notify_format: Incomplete
    request_rate_per_sec: float
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    devices: list[str]
    channels: list[str]
    invalid_targets: list[str]
    include_image: Incomplete
    level: Incomplete
    group: Incomplete
    sound: Incomplete
    click: Incomplete
    def __init__(self, targets: list[str] | str | None = None, include_image: bool = True, level: str | None = None, group: str | None = None, sound: str | None = None, click: str | None = None, **kwargs: Any) -> None:
        """Initialize Opush Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_format: NotifyFormat | None = None, **kwargs: Any) -> bool:
        """Perform Opush Notification."""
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
           https://opu.sh/{push_key}
           https://opu.sh/c/{channel_key}
        """
