from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

INCIDENTIO_HTTP_ERROR_MAP: Incomplete

class IncidentIOAction:
    """Tracks the actions supported by the incident.io plugin."""
    MAP: str
    TRIGGER: str
    RESOLVE: str

INCIDENTIO_ACTIONS: Incomplete

class NotifyIncidentIO(NotifyBase):
    """A wrapper for incident.io Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    source: Incomplete
    token: Incomplete
    action: Incomplete
    dedup: Incomplete
    click: Incomplete
    metadata: Incomplete
    def __init__(self, source: str, token: str, action: str | None = None, dedup: str | None = None, click: str | None = None, metadata: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize incident.io Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_passthrough: bool = False, **kwargs: Any) -> bool:
        """Perform incident.io Notification."""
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
        """Support https://api.incident.io/v2/alert_events/http/SOURCE_ID."""
