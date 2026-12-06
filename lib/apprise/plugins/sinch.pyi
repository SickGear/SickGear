from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class SinchRegion:
    """Defines the Sinch Server Regions."""
    USA: str
    EUROPE: str

SINCH_REGIONS: Incomplete

class NotifySinch(NotifyBase):
    """A wrapper for Sinch Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    request_rate_per_sec: float
    validity_period: int
    setup_url: str
    notify_url: str
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    service_plan_id: Incomplete
    api_token: Incomplete
    region: Incomplete
    source: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, service_plan_id, api_token, source, targets=None, region=None, **kwargs) -> None:
        """Initialize Sinch Object."""
    def send(self, body, title: str = '', notify_type=..., **kwargs):
        """Perform Sinch Notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
