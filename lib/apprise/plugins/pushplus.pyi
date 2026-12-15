from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

PUSHPLUS_RESPONSE_CODES: Incomplete
PUSHPLUS_FORMAT_MAP: Incomplete
PUSHPLUS_FORMAT_DEFAULT: str
PUSHPLUS_TEMPLATES: Incomplete

class PushPlusChannel:
    """Defines the PushPlus delivery channels.

    The channel controls where the rendered notification is delivered.
    It is supplied as the channel= (or mode=) query parameter in the
    Apprise URL, e.g. pushplus://{token}?channel=mail.
    """
    WECHAT: str
    APP: str
    EXTENSION: str
    WEBHOOK: str
    CLAWBOT: str
    CMCC: str
    QQ: str
    WECOM: str
    MAIL: str
    SMS: str
    VOICE: str

PUSHPLUS_CHANNELS: Incomplete
PUSHPLUS_CHANNEL_DEFAULT: Incomplete
IS_TOPIC: Incomplete
PUSHPLUS_SCHEMA_MAP: Incomplete

class NotifyPushplus(NotifyBase):
    """A wrapper for PushPlus Notifications."""
    service_name: Incomplete
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    batch_url: str
    body_maxlen: int
    title_maxlen: int
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    channel: Incomplete
    topics: Incomplete
    friends: Incomplete
    invalid_targets: Incomplete
    option: Incomplete
    webhook: Incomplete
    template: Incomplete
    callback_url: Incomplete
    def __init__(self, token: str, targets: str | list[str] | None = None, channel: str | list[str] | None = None, webhook: str | None = None, option: str | None = None, template: str | None = None, callback_url: str | None = None, **kwargs: Any) -> None:
        """Initialize Pushplus Object."""
    def _post_payload(self, url: str, payload: dict[str, Any], headers: dict[str, str]) -> bool:
        """Helper to post a payload to Pushplus; returns True on success."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform PushPlus Notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another similar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """Support native PushPlus API URLs of the form:
        https://www.pushplus.plus/send?token=TOKEN[&other_params]
        https://www.pushplus.plus/send/{token}[?other_params]
        https://www.pushplus.plus/batchSend?token=TOKEN[&other_params]
        """
