from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

IS_CHAT_ID: Incomplete

class NotifyBale(NotifyBase):
    """A wrapper for Bale Bot Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    attachment_support: bool
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, targets: Any | None = None, **kwargs: Any) -> None:
        """Initialize Bale Object."""
    def _post(self, method: str, target: str, payload: dict[str, Any], files: dict[str, Any] | None = None) -> bool:
        """Post one Bale API call for ``target`` and return its success."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: AppriseAttachment | None = None, **kwargs: Any) -> bool:
        """Perform Bale Notification."""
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
