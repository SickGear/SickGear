from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class PagerDutySeverity:
    """Defines the Pager Duty Severity Levels."""
    INFO: str
    WARNING: str
    ERROR: str
    CRITICAL: str

PAGERDUTY_SEVERITY_MAP: Incomplete
PAGERDUTY_SEVERITIES: Incomplete

class PagerDutyAction:
    """Tracks the actions supported by the Pager Duty plugin."""
    TRIGGER: str
    MAP: str
    RESOLVE: str

PAGERDUTY_ACTIONS: Incomplete

class PagerDutyRegion:
    US: str
    EU: str

PAGERDUTY_API_LOOKUP: Incomplete
PAGERDUTY_REGIONS: Incomplete

class NotifyPagerDuty(NotifyBase):
    """A wrapper for Pager Duty Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    body_maxlen: int
    title_maxlen: int
    image_size: Incomplete
    default_region: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    apikey: Incomplete
    integration_key: Incomplete
    source: Incomplete
    component: Incomplete
    region_name: Incomplete
    severity: Incomplete
    click: Incomplete
    class_id: Incomplete
    group: Incomplete
    details: Incomplete
    include_image: Incomplete
    action: Incomplete
    dedup: Incomplete
    def __init__(self, apikey: str, integrationkey: str | None = None, source: str | None = None, component: str | None = None, group: str | None = None, class_id: str | None = None, include_image: bool = True, click: str | None = None, details: dict[str, str] | None = None, region_name: str | None = None, severity: str | None = None, action: str | None = None, dedup: str | None = None, **kwargs: Any) -> None:
        """Initialize Pager Duty Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Send our PagerDuty Notification."""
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
