from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.http import is_secure_http_url as is_secure_http_url, read_bounded_response as read_bounded_response
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

HANDLE_HOST_PARSE_RE: Incomplete
IS_USER: Incomplete

class NotifyBlueSky(NotifyBase):
    """A wrapper for BlueSky Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    attachment_support: bool
    clock_skew: Incomplete
    access_token_lifetime_sec: Incomplete
    xrpc_suffix_did: str
    xrpc_suffix_session: str
    xrpc_suffix_record: str
    xrpc_suffix_blob: str
    plc_directory: str
    request_rate_per_sec: int
    ratelimit_reset: Incomplete
    ratelimit_remaining: int
    bluesky_default_host: str
    max_response_bytes: Incomplete
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    __access_token: Incomplete
    __refresh_token: Incomplete
    __access_token_expiry: Incomplete
    __endpoint: Incomplete
    host: Incomplete
    user: Incomplete
    def __init__(self, **kwargs) -> None:
        """Initialize BlueSky Object."""
    def send(self, body, title: str = '', notify_type=..., attach=None, **kwargs):
        """Perform BlueSky Notification."""
    def get_identifier(self, user=None):
        """Performs a Decentralized User Lookup and returns the identifier."""
    def login(self):
        """A simple wrapper to authenticate with the BlueSky Server."""
    def _loggable_content(self, body, credentials: bool = False):
        """Return enough of a reply for a useful debug log entry.

        A reply to a request that carried our password is held back while
        secure logging is on.
        """
    def _fetch(self, url, payload=None, params=None, method: str = 'POST', content_type=None, credentials: bool = False, auth: bool = True, max_response_bytes=None):
        """Wrapper to BlueSky API requests object.

        Set ``credentials`` when the payload contains a password. This hides
        the payload from logs and prevents redirects to another server.

        Set ``auth`` to False for lookups made against somebody else's
        server, so our session token is not handed to them.

        Set ``max_response_bytes`` to discard replies larger than the limit.
        """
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
        instantiate this object."""
