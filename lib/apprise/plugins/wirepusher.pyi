from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_choice as parse_choice, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

WIREPUSHER_CRYPTO_SUPPORT: bool
WIREPUSHER_ID_REGEX: Incomplete

class WirePusherPriority:
    """WirePusher priorities."""
    NORMAL: str
    EMERGENCY: str

WIREPUSHER_PRIORITIES: Incomplete

class NotifyWirePusher(NotifyBase):
    """A wrapper for WirePusher Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    default_batch_size: int
    request_rate_per_sec: float
    requirements: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    wp_type: Incomplete
    priority: Incomplete
    callback: Incomplete
    action: Incomplete
    image_url: Incomplete
    password: Incomplete
    def __init__(self, targets: str | list[str] | None = None, wp_type: str | None = None, priority: str | None = None, callback: str | None = None, action: str | None = None, image_url: str | None = None, password: str | None = None, **kwargs: Any) -> None:
        """Initialize WirePusher Object."""
    @staticmethod
    def encrypt(text: str, password: str, iv: bytes) -> str:
        """Encrypt text the way the WirePusher app expects.

        AES-128-CBC with PKCS#7 padding; the key is the first 32 hex
        characters of SHA-1(password) and the base64 result uses '-', '.'
        and '_' for '+', '/' and '='.
        """
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform WirePusher Notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of requests a notification will make."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def runtime_deps() -> tuple[str, ...]:
        """Return optional runtime dependency package names."""
