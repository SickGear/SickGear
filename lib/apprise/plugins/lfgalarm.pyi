from ..common import NotifyType as NotifyType, OverflowMode as OverflowMode
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

LFG_ALARM_HTTP_ERROR_MAP: Incomplete

class NotifyLFGAlarm(NotifyBase):
    """A wrapper for LFG Alarm Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    overflow_mode: Incomplete
    token: Incomplete
    def __init__(self, token: str, **kwargs: Any) -> None:
        """Initialize LFG Alarm Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform LFG Alarm Notification."""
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
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """Support https://api.lfg.gm/horn/TOKEN."""
