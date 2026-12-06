from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_email as is_email, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

BETTERSTACK_HTTP_ERROR_MAP: Incomplete

class BetterStackMode:
    """Tracks the mode of operation for the Better Stack plugin."""
    INCIDENT: str
    LOGS: str

BETTERSTACK_ALERT_METHODS: Incomplete
BETTERSTACK_LOG_LEVELS: Incomplete

class NotifyBetterStack(NotifyBase):
    """A wrapper for Better Stack Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    incident_url: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    mode: Incomplete
    token: Incomplete
    from_addr: Incomplete
    targets: Incomplete
    policy: Incomplete
    alert: Incomplete
    team_wait: Incomplete
    def __init__(self, token: str, from_addr: str | None = None, targets: str | list[str] | None = None, policy: str | None = None, alert: str | list[str] | None = None, team_wait: int | str | None = None, **kwargs: Any) -> None:
        """Initialize Better Stack Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Better Stack Notification."""
    def _post(self, url: str, payload: dict[str, Any]) -> bool:
        """Post ``payload`` to ``url`` and return whether it was accepted."""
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
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
