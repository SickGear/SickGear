from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

ILERT_HTTP_ERROR_MAP: Incomplete

class ILertAction:
    """Tracks the actions supported by the ilert plugin."""
    MAP: str
    TRIGGER: str
    ACKNOWLEDGE: str
    RESOLVE: str

ILERT_ACTIONS: Incomplete
ILERT_EVENT_TYPES: Incomplete
ILERT_PRIORITIES: Incomplete

class NotifyILert(NotifyBase):
    """A wrapper for ilert Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    image_size: Incomplete
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    key: Incomplete
    action: Incomplete
    dedup: Incomplete
    priority: Incomplete
    routing_key: Incomplete
    click: Incomplete
    include_image: Incomplete
    labels: Incomplete
    def __init__(self, key: str, action: str | None = None, dedup: str | None = None, priority: str | None = None, routing_key: str | None = None, click: str | None = None, include_image: bool = True, labels: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize ilert Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_passthrough: bool = False, **kwargs: Any) -> bool:
        """Perform ilert Notification."""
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
