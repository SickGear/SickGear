from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

SQUADCAST_HTTP_ERROR_MAP: Incomplete

class SquadcastRegion:
    """Tracks the regions Squadcast is hosted in."""
    US: str
    EU: str

SQUADCAST_API_LOOKUP: Incomplete
SQUADCAST_REGIONS: Incomplete

class SquadcastAction:
    """Tracks the actions supported by the Squadcast plugin."""
    MAP: str
    TRIGGER: str
    RESOLVE: str

SQUADCAST_ACTIONS: Incomplete
SQUADCAST_PRIORITIES: Incomplete

class NotifySquadcast(NotifyBase):
    """A wrapper for Squadcast Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_format: Incomplete
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    key: Incomplete
    region_name: Incomplete
    action: Incomplete
    dedup: Incomplete
    priority: Incomplete
    tags_map: Incomplete
    def __init__(self, key: str, region_name: str | None = None, action: str | None = None, dedup: str | None = None, priority: str | None = None, tags: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize Squadcast Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_passthrough: bool = False, **kwargs: Any) -> bool:
        """Perform Squadcast Notification."""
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
        """Support https://api.squadcast.com/v2/incidents/api/KEY."""
