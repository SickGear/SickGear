from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_choice as parse_choice, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class StrmlabsCall:
    ALERT: str
    DONATION: str

STRMLABS_CALLS: Incomplete

class StrmlabsAlert:
    FOLLOW: str
    SUBSCRIPTION: str
    DONATION: str
    HOST: str

STRMLABS_ALERTS: Incomplete

class NotifyStreamlabs(NotifyBase):
    """A wrapper to Streamlabs Donation Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    access_token: Incomplete
    call: Incomplete
    alert_type: Incomplete
    image_href: Incomplete
    sound_href: Incomplete
    duration: Incomplete
    special_text_color: Incomplete
    amount: Incomplete
    currency: Incomplete
    name: Incomplete
    identifier: Incomplete
    def __init__(self, access_token, call=..., alert_type=..., image_href: str = '', sound_href: str = '', duration: int = 1000, special_text_color: str = '', amount: int = 0, currency: str = 'USD', name: str = 'Anon', identifier: str = 'Apprise', **kwargs) -> None:
        """Initialize Streamlabs Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Streamlabs notification call (either donation or alert)"""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object.

        Syntax:
          strmlabs://access_token
        """
