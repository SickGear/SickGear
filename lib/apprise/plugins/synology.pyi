from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import URL_ENCODED_PATH_SAFE_CHARS as URL_ENCODED_PATH_SAFE_CHARS, URL_SEGMENT_SAFE_CHARS as URL_SEGMENT_SAFE_CHARS
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class NotifySynology(NotifyBase):
    """A wrapper for Synology Chat Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    title_maxlen: int
    request_rate_per_sec: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    token: Incomplete
    fullpath: Incomplete
    file_url: Incomplete
    headers: Incomplete
    def __init__(self, token=None, headers=None, file_url=None, **kwargs) -> None:
        """Initialize Synology Chat Object.

        headers can be a dictionary of key/value pairs that you want to
        additionally include as part of the server headers to post with
        """
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Synology Chat Notification."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
