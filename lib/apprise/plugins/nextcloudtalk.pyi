from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class NotifyNextcloudTalk(NotifyBase):
    """A wrapper for Nextcloud Talk Notifications."""
    service_name: Incomplete
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    title_maxlen: int
    body_maxlen: int
    overflow_amalgamate_title: bool
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    secret: Incomplete
    targets: Incomplete
    silent: Incomplete
    url_prefix: Incomplete
    headers: Incomplete
    def __init__(self, targets: Any | None = None, headers: dict[str, str] | None = None, url_prefix: str | None = None, secret: str | None = None, silent: bool | None = None, **kwargs: Any) -> None:
        """Initialize Nextcloud Talk Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Nextcloud Talk Notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
