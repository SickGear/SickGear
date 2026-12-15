import requests
from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

VK_API_URL: str
VK_API_VERSION: str
IS_PEER_ID: Incomplete
IS_QUERY_STRING: Incomplete
VK_PHOTO_TYPES: Incomplete
VK_MAX_ATTACHMENTS: int

class NotifyVK(NotifyBase):
    """A wrapper for VK Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    body_maxlen: int
    title_maxlen: int
    request_rate_per_sec: float
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    preview: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, targets: Any | None = None, preview: bool | None = None, **kwargs: Any) -> None:
        """Initialize VK Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, **kwargs: Any) -> bool:
        """Perform VK Notification."""
    def _upload(self, target: str, attachment: AttachBase) -> str | None:
        """Upload a file for one chat.

        - Returns the text that attaches the file to a message.
        - Returns None if the upload failed.
        """
    def _fetch(self, method: str, payload: dict[str, Any], name: str = 'notification') -> tuple[bool, dict[str, Any]]:
        """Shared helper for every call made to the VK API.

        - Returns the success flag and the response's JSON content.
        """
    @staticmethod
    def _json(r: requests.Response) -> dict[str, Any]:
        """Return a response's JSON object, or ``{}`` if it holds none."""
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
