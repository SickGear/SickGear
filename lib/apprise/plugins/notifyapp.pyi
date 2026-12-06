from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

NOTIFYAPP_HTTP_ERROR_MAP: Incomplete

class NotifyNotifyApp(NotifyBase):
    """A wrapper for Notify! Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    image_size: Incomplete
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    device: Incomplete
    token: Incomplete
    include_image: Incomplete
    thread: Incomplete
    urgent: Incomplete
    def __init__(self, device: str, token: str, include_image: bool = True, thread: str | None = None, urgent: bool | None = None, **kwargs: Any) -> None:
        """Initialize Notify! Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Notify! Notification."""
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
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """
        Support:
           https://push.getnotifyapp.com/notify/{device}?token={token}
           https://push.getnotifyapp.com/notify-json/{device}?token={token}
           https://push.getnotifyapp.com/notify-group/{group}?token={token}
        """
