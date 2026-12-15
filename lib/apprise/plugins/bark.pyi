from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, ApprisePluginException as ApprisePluginException
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

BARK_AESGCM_SUPPORT: bool
BARK_SOUNDS: Incomplete

class NotifyBarkLevel:
    """Defines the Bark Level options."""
    ACTIVE: str
    TIME_SENSITIVE: str
    PASSIVE: str
    CRITICAL: str

BARK_LEVELS: Incomplete

class NotifyBarkAction:
    """Defines the Bark tap action options."""
    ALERT: str
    NONE: str

BARK_ACTIONS: Incomplete
BARK_AES_KEY_LENGTHS: Incomplete
BARK_GCM_IV_RANDOM_BYTES: int
BARK_GCM_IV_LENGTH: int

class NotifyBark(NotifyBase):
    """A wrapper for Notify Bark Notifications."""
    service_name: str
    requirements: Incomplete
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    image_size: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    notify_url: Incomplete
    category: Incomplete
    group: Incomplete
    targets: Incomplete
    include_image: Incomplete
    click: Incomplete
    badge: Incomplete
    sound: Incomplete
    volume: Incomplete
    call: Incomplete
    subtitle: Incomplete
    copy: Incomplete
    action: Incomplete
    archive: Incomplete
    ttl: Incomplete
    notification_id: Incomplete
    delete: Incomplete
    encryption_key: Incomplete
    _cipher: Incomplete
    icon: Incomplete
    level: Incomplete
    def __init__(self, targets: str | list[str] | None = None, include_image: bool = True, sound: str | None = None, category: str | None = None, group: str | None = None, level: str | None = None, click: str | None = None, badge: int | str | None = None, volume: int | str | None = None, icon: str | None = None, call: bool | str | None = None, subtitle: str | None = None, copy: str | None = None, action: str | None = None, archive: bool | str | None = None, ttl: int | str | None = None, notification_id: str | None = None, delete: bool | str | None = None, encryption_key: str | None = None, **kwargs: Any) -> None:
        """Initialize Notify Bark Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Bark Notification."""
    def _encrypt_payload(self, payload):
        """Encrypt one Bark parameter object with a fresh AES-GCM IV."""
    @property
    def url_identifier(self):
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
    def runtime_deps():
        """Return optional runtime dependency package names."""
