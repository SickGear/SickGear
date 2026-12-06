from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class SMSManagerGateway:
    """The different gateway values."""
    HIGH: str
    ECONOMY: str
    LOW: str
    DIRECT: str

SMS_MANAGER_GATEWAYS: Incomplete

class NotifySMSManager(NotifyBase):
    """A wrapper for SMS Manager Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    default_batch_size: int
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    gateway: Incomplete
    batch: Incomplete
    sender: Incomplete
    targets: Incomplete
    def __init__(self, apikey=None, sender=None, targets=None, batch=None, gateway=None, **kwargs) -> None:
        """Initialize SMS Manager Object."""
    def send(self, body, title: str = '', notify_type=..., **kwargs):
        """Perform SMS Manager Notification."""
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
