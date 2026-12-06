from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class PagerTreeAction:
    CREATE: str
    ACKNOWLEDGE: str
    RESOLVE: str
    MAP: str

class PagerTreeUrgency:
    SILENT: str
    LOW: str
    MEDIUM: str
    HIGH: str
    CRITICAL: str

PAGERTREE_ACTIONS: Incomplete
PAGERTREE_URGENCIES: Incomplete
PAGERTREE_HTTP_ERROR_MAP: Incomplete

class NotifyPagerTree(NotifyBase):
    """A wrapper for PagerTree Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    integration: Incomplete
    thirdparty: Incomplete
    headers: Incomplete
    payload_extras: Incomplete
    meta_extras: Incomplete
    action: Incomplete
    urgency: Incomplete
    __tags: Incomplete
    def __init__(self, integration: str, action: str | None = None, thirdparty: str | None = None, urgency: str | None = None, tags: str | None = None, headers: dict[str, str] | None = None, payload_extras: dict[str, str] | None = None, meta_extras: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize PagerTree Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform PagerTree Notification."""
    @property
    def url_identifier(self):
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
