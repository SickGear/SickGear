from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_choice as parse_choice, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class GorushPlatform:
    """The device platforms Gorush can deliver to."""
    IOS: str
    ANDROID: str
    HUAWEI: str

GORUSH_PLATFORMS: Incomplete
GORUSH_PLATFORM_MAP: Incomplete
GORUSH_PRIORITIES: Incomplete
GORUSH_HTTP_ERROR_MAP: Incomplete
GORUSH_FAILED_PUSH: str

class NotifyGorush(NotifyBase):
    """Send push notifications through a Gorush server."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    request_rate_per_sec: int
    notify_format: Incomplete
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    platform: Incomplete
    priority: Incomplete
    badge: Incomplete
    topic: Incomplete
    sound: Incomplete
    data_kwargs: Incomplete
    targets: Incomplete
    def __init__(self, targets: Any | None = None, platform: str | None = None, priority: str | None = None, topic: str | None = None, sound: str | None = None, badge: Any | None = None, data_kwargs: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize a Gorush notification."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Push the notification to every device token in one request."""
    def __len__(self) -> int:
        """Return the number of requests this notification makes."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Return the settings that identify this Gorush server.

        Targets are excluded so delivery can be tracked per device.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Return a Gorush URL for the current settings and targets."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse a Gorush URL into constructor arguments."""
