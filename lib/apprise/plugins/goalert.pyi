from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import URL_PATH_SAFE_CHARS as URL_PATH_SAFE_CHARS, parse_choice as parse_choice, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

IS_INTEGRATION_KEY: Incomplete
GOALERT_API_PATH: str

class GoAlertAction:
    """Tracks the actions supported by the GoAlert plugin."""
    MAP: str
    TRIGGER: str
    CLOSE: str

GOALERT_ACTIONS: Incomplete
GOALERT_HTTP_ERROR_MAP: Incomplete

class NotifyGoAlert(NotifyBase):
    """A wrapper for GoAlert Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    title_maxlen: int
    body_maxlen: int
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    action: Incomplete
    dedup: Incomplete
    meta: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, targets: str | list[str] | None = None, action: str | None = None, dedup: str | None = None, meta: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize GoAlert Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_passthrough: bool = False, **kwargs: Any) -> bool:
        """Perform GoAlert Notification."""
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
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
