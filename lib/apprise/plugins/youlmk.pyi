from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

YOULMK_HTTP_ERROR_MAP: Incomplete
YOULMK_PRIORITIES: Incomplete
YOULMK_DEFAULT_PRIORITIES: Incomplete

def youlmk_priority(value: Any) -> str | None:
    """Resolve a full or short-form priority (e.g. 'crit', 'c') to one of
    YouLMK's four, or None when it matches none."""

class NotifyYouLMK(NotifyBase):
    """A wrapper for YouLMK Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    key_url: str
    title_maxlen: int
    body_maxlen: int
    url_label_maxlen: int
    request_rate_per_sec: float
    image_size: Incomplete
    attachment_support: bool
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    priority: Incomplete
    priority_map: Incomplete
    link: Incomplete
    url_label: Incomplete
    group: Incomplete
    include_image: Incomplete
    def __init__(self, token: str, priority: str | None = None, info: str | None = None, success: str | None = None, warning: str | None = None, failure: str | None = None, link: str | None = None, url_label: str | None = None, group: str | None = None, include_image: bool = False, **kwargs: Any) -> None:
        """Initialize YouLMK Object."""
    @property
    def is_token(self) -> bool:
        """True when the credential is the bearer token, False for the URL
        key."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform YouLMK Notification."""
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
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """Support the key door pasted straight from the source's Key screen:

        https://youlmk.com/k/{key}
        """
