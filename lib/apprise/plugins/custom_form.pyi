from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import URL_ENCODED_PATH_SAFE_CHARS as URL_ENCODED_PATH_SAFE_CHARS
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class FORMPayloadField:
    """Identifies the fields available in the FORM Payload."""
    VERSION: str
    TITLE: str
    MESSAGE: str
    MESSAGETYPE: str

METHODS: Incomplete

class NotifyForm(NotifyBase):
    """A wrapper for Form Notifications."""
    __attach_as_re: Incomplete
    attach_as_count: str
    attach_as_default: Incomplete
    service_name: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    notify_format: Incomplete
    image_size: Incomplete
    request_rate_per_sec: int
    form_version: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    fullpath: Incomplete
    method: Incomplete
    attach_as: Incomplete
    attach_multi_support: bool
    payload_map: Incomplete
    params: Incomplete
    headers: Incomplete
    payload_overrides: Incomplete
    payload_extras: Incomplete
    def __init__(self, headers=None, method=None, payload=None, params=None, attach_as=None, **kwargs) -> None:
        """Initialize Form Object.

        headers can be a dictionary of key/value pairs that you want to
        additionally include as part of the server headers to post with
        """
    def send(self, body, title: str = '', notify_type=..., attach=None, **kwargs):
        """Perform Form Notification."""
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
