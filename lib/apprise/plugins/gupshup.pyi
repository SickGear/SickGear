from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

GUPSHUP_HTTP_ERROR_MAP: Incomplete
IS_TEMPLATE_KEY: Incomplete

class NotifyGupshup(NotifyBase):
    """A wrapper for Gupshup WhatsApp Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    template_url: str
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    app: Incomplete
    apikey: Incomplete
    source: Incomplete
    template: Incomplete
    template_mapping: Incomplete
    template_params: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, app: str | None = None, apikey: str | None = None, source: str | None = None, targets: Any | None = None, template: str | None = None, template_mapping: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize Gupshup Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Gupshup Notification."""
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
