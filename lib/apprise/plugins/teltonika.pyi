from ..common import NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

TELTONIKA_HTTP_ERROR_MAP: Incomplete

class NotifyTeltonika(NotifyBase):
    """A wrapper for Teltonika SMS Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    body_maxlen: int
    title_maxlen: int
    request_rate_per_sec: float
    storage_mode: Incomplete
    token_expiry: int
    token_expiry_edge: int
    token_expiry_max: int
    modem_expiry: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    modem: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, targets: Any | None = None, modem: str | None = None, **kwargs: Any) -> None:
        """Initialize Teltonika Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Teltonika Notification."""
    def login(self) -> str | None:
        """Sign in to the router and return a login token."""
    def find_modem(self, token: str) -> str | None:
        """Look up the router's primary modem."""
    def _fetch(self, path: str, payload: dict[str, Any] | None = None, token: str | None = None, name: str = 'notification', throttle: bool = True, secret: bool = False) -> tuple[bool, dict[str, Any]]:
        """Shared helper for every call made to the router's API.

        - A payload is sent as a POST; without one a GET is made.
        - Returns the success flag and the response's JSON content.
        """
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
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
