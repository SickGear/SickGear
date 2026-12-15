from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class WPushChannel:
    """WPUSH delivery channels."""
    WECHAT: str
    APP: str
    SMS: str
    MAIL: str
    WEBHOOK: str
    DINGTALK: str
    FEISHU: str
    WECHAT_WORK: str
    CLAWBOT: str
    QQBOT: str

WPUSH_CHANNELS: Incomplete
WPUSH_CHANNEL_DEFAULT: Incomplete

class NotifyWPush(NotifyBase):
    """A wrapper for WPUSH Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    channels: Incomplete
    topics: Incomplete
    group: Incomplete
    click_url: Incomplete
    def __init__(self, apikey, targets=None, channel=None, group=None, click_url=None, **kwargs) -> None:
        """Initialize WPUSH Object."""
    def __len__(self) -> int:
        """Return the topic count, or one for a direct send."""
    def send(self, body, title: str = '', notify_type=..., **kwargs):
        """Perform WPUSH Notification."""
    @property
    def url_identifier(self):
        """Return the fields that uniquely identify this WPUSH account.

        Topics are targets, so they are excluded.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Build a WPUSH URL from this configuration."""
    @staticmethod
    def parse_url(url):
        """Parse a WPUSH URL into constructor arguments."""
    @staticmethod
    def parse_native_url(url):
        """Parse a native WPUSH API URL such as:
        https://api.wpush.cn/api/v1/send?apikey=KEY[&channel=...]
        """
