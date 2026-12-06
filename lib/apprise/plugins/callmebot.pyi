from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, is_uuid as is_uuid, parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list, parse_phone_no as parse_phone_no, parse_qsd as parse_qsd, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class CallMeBotMode:
    """The CallMeBot channels a notification can be sent through."""
    WHATSAPP: str
    SIGNAL: str
    MESSENGER: str
    TELEGRAM: str
    CALL: str

CALLMEBOT_MODES: Incomplete
CALLMEBOT_KEYLESS_MODES: Incomplete
CALLMEBOT_URLS: Incomplete
CALLMEBOT_NATIVE_PATHS: Incomplete
CALLMEBOT_ERRORS: Incomplete
CALLMEBOT_WHATSAPP_OK: str
CALLMEBOT_HTTP_ERROR_MAP: Incomplete
CALLMEBOT_CC_MODES: Incomplete
IS_USER: Incomplete

class NotifyCallMeBot(NotifyBase):
    """A wrapper for CallMeBot Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    mode: Incomplete
    preview: Incomplete
    lang: Incomplete
    repeat: Incomplete
    cc: Incomplete
    timeout: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey: str | None = None, targets: Any | None = None, mode: str | None = None, preview: bool | None = None, lang: str | None = None, repeat: int | None = None, cc: str | None = None, timeout: int | None = None, **kwargs: Any) -> None:
        """Initialize CallMeBot Object."""
    @property
    def body_maxlen(self) -> int:
        """The maximum length of one message for the active mode."""
    @property
    def request_rate_per_sec(self) -> float:
        """Seconds to wait between requests for the active mode."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform CallMeBot Notification."""
    def _send(self, url: str, params: dict[str, str], target: str) -> bool:
        """Send one CallMeBot request and return whether it was accepted."""
    def _hide_key(self, text: str) -> str:
        """Return the text with our API key (as written or URL-encoded)
        masked out, so it is safe to log."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another similar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """Support the web addresses CallMeBot gives out, such as
        https://api.callmebot.com/whatsapp.php?phone=...&apikey=..."""
