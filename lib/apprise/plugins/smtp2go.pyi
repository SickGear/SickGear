from .. import exception as exception
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_email as is_email, parse_bool as parse_bool, parse_emails as parse_emails, validate_regex as validate_regex
from ..utils.sanitize import sanitize_payload as sanitize_payload
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

SMTP2GO_HTTP_ERROR_MAP: Incomplete

class NotifySMTP2Go(NotifyBase):
    """A wrapper for SMTP2Go Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    request_rate_per_sec: float
    setup_url: str
    notify_url: str
    attachment_support: bool
    notify_format: Incomplete
    default_batch_size: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    apikey: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    cc: Incomplete
    bcc: Incomplete
    names: Incomplete
    headers: Incomplete
    batch: Incomplete
    from_name: Incomplete
    from_addr: Incomplete
    def __init__(self, apikey, targets, cc=None, bcc=None, from_name=None, headers=None, batch: bool = False, **kwargs) -> None:
        """Initialize SMTP2Go Object."""
    def send(self, body, title: str = '', notify_type=..., attach=None, **kwargs):
        """Perform SMTP2Go Notification."""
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
