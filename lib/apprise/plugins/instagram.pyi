from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

IS_IGSID: Incomplete
INSTAGRAM_ATTACHMENT_TYPES: Incomplete

class NotifyInstagram(NotifyBase):
    """A wrapper for Instagram Direct Message Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    graph_version: str
    notify_url: str
    instagram_host: str
    facebook_host: str
    request_rate_per_sec: float
    attachment_support: bool
    notify_format: Incomplete
    title_maxlen: int
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    api_host: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str | None = None, targets: Any | None = None, **kwargs: Any) -> None:
        """Initialize Instagram Object."""
    def _post(self, target: str, message: dict[str, Any], attachment: AttachBase | None = None) -> bool:
        """Send one message (and optionally one file) to ``target``."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: AppriseAttachment | None = None, **kwargs: Any) -> bool:
        """Perform Instagram Notification."""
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
