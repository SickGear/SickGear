from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

IS_CHAT_ID: Incomplete
IS_USER_ID: Incomplete

class MaxVersion:
    """The MAX Bot API versions we can talk to."""
    V1: str
    V2: str

MAX_VERSIONS: Incomplete
MAX_API_HOSTS: Incomplete
MAX_FORMATS: Incomplete
MAX_UPLOAD_TYPES: Incomplete
MAX_HTTP_ERROR_MAP: Incomplete

class NotifyMax(NotifyBase):
    """A wrapper for MAX Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    notify_format: Incomplete
    body_maxlen: int
    title_maxlen: int
    request_rate_per_sec: float
    attachment_ready_retries: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    version: Incomplete
    silent: Incomplete
    preview: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, targets: Any | None = None, version: str | None = None, silent: bool | None = None, preview: bool | None = None, **kwargs: Any) -> None:
        """Initialize MAX Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, body_format: NotifyFormat | None = None, **kwargs: Any) -> bool:
        """Perform MAX Notification."""
    def _send_message(self, target: str, payload: dict[str, Any]) -> bool:
        """Send one message to a chat or user."""
    def _upload(self, attachment: AttachBase) -> tuple[str, str] | None:
        """Upload a file to MAX.

        - Returns the attachment type and its token.
        - Returns None if the upload failed.
        """
    def _fetch(self, path: str, payload: dict[str, Any] | None = None, params: dict[str, str] | None = None, name: str = 'notification', throttle: bool = True) -> tuple[bool, dict[str, Any]]:
        """Shared helper for every call made to the MAX Bot API.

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
