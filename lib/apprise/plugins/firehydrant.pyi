from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

FIREHYDRANT_HTTP_ERROR_MAP: Incomplete
FIREHYDRANT_PRIORITY_ANNOTATION: str

class FireHydrantAction:
    """Tracks the actions supported by the FireHydrant plugin."""
    MAP: str
    TRIGGER: str
    RESOLVE: str

FIREHYDRANT_ACTIONS: Incomplete
FIREHYDRANT_LEVELS: Incomplete
FIREHYDRANT_LEVEL_MAP: Incomplete
FIREHYDRANT_PRIORITIES: Incomplete

class NotifyFireHydrant(NotifyBase):
    """A wrapper for FireHydrant Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    image_size: Incomplete
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    token: Incomplete
    action: Incomplete
    level: Incomplete
    priority: Incomplete
    dedup: Incomplete
    click: Incomplete
    event_tags: Incomplete
    include_image: Incomplete
    annotations: Incomplete
    def __init__(self, token: str, action: str | None = None, level: str | None = None, priority: str | None = None, dedup: str | None = None, click: str | None = None, tags: str | list[str] | None = None, include_image: bool = True, annotations: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize FireHydrant Object."""
    def _choice(self, name: str, value: str | None, values: tuple[str, ...]) -> str | None:
        """Return the entry of ``values`` that ``value`` starts, if any."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform FireHydrant Notification."""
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
        """Support https://signals.firehydrant.com/v1/process/TOKEN."""
