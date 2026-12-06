from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_hostname as is_hostname, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class RevoltMode:
    """Define Revolt Notification Modes."""
    CLOUD: str
    PRIVATE: str

REVOLT_MODES: Incomplete

class NotifyRevolt(NotifyBase):
    """A wrapper for Revolt Notifications."""
    service_name: str
    service_url: str
    protocol: Incomplete
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    __auto_cloud_host: Incomplete
    default_private_notify_path: str
    attachment_support: bool
    image_size: Incomplete
    request_rate_per_sec: int
    clock_skew: Incomplete
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    mode: Incomplete
    fullpath: Incomplete
    bot_token: Incomplete
    targets: Incomplete
    icon_url: Incomplete
    link: Incomplete
    ratelimit_reset: Incomplete
    ratelimit_remaining: float
    def __init__(self, bot_token: str, targets: str | list[str] | None, icon_url: str | None = None, link: str | None = None, mode: str | None = None, fullpath: str | None = None, **kwargs: Any) -> None:
        """Initialize Revolt Object."""
    def send(self, body, title: str = '', notify_type=..., **kwargs):
        """Perform Revolt Notification."""
    def _send(self, payload, channel_id, retries: int = 1, **kwargs):
        """Wrapper to the requests (post) object."""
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
