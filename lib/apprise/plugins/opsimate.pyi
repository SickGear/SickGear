from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import URL_PATH_SAFE_CHARS as URL_PATH_SAFE_CHARS, parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

OPSIMATE_HTTP_ERROR_MAP: Incomplete

class OpsiMateSeverity:
    """The severities OpsiMate accepts."""
    INFO: str
    WARNING: str
    CRITICAL: str

OPSIMATE_SEVERITY_MAP: Incomplete
OPSIMATE_SEVERITIES: Incomplete

class OpsiMateStatus:
    """The alert states OpsiMate accepts."""
    FIRING: str
    RESOLVED: str

class OpsiMateAction:
    """Tracks the actions supported by the OpsiMate plugin."""
    MAP: str
    TRIGGER: str
    RESOLVE: str

OPSIMATE_ACTIONS: Incomplete

class NotifyOpsiMate(NotifyBase):
    """A wrapper for OpsiMate Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    request_rate_per_sec: int
    attachment_support: bool
    notify_path: str
    opsimate_source_tag: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    apikey: Incomplete
    action: Incomplete
    dedup: Incomplete
    click: Incomplete
    severity: Incomplete
    xtags: Incomplete
    def __init__(self, apikey: str, action: str | None = None, dedup: str | None = None, click: str | None = None, severity: str | None = None, xtags: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize OpsiMate Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform OpsiMate Notification."""
    @staticmethod
    def _validation_details(content: Any) -> str:
        """Reduces OpsiMate's 400 response to the message its details
        carry, falling back to the raw body when it is not what we expect."""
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
