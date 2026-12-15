from ..common import NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.base64 import base64_urlencode as base64_urlencode
from ..utils.parse import parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

PUSHWARD_E2EE_SUPPORT: bool
PUSHWARD_HTTP_ERROR_MAP: Incomplete
PUSHWARD_LEVELS: Incomplete
PUSHWARD_DEFAULT_LEVELS: Incomplete
VALIDATE_ENCRYPTION_KEY: Incomplete
PUSHWARD_ENVELOPE_MAXLEN: int
PUSHWARD_PLAINTEXT_MAXLEN: Incomplete

def pushward_level(value):
    """Resolve a full or short-form level (e.g. 'crit', 'c') to a canonical
    PushWard level, or None if it does not match one."""
def pushward_hkdf(key: bytes, info: bytes, length: int) -> bytes:
    """Derive pw1 key material with HKDF-SHA256 and an empty salt."""

class NotifyPushWard(NotifyBase):
    """A wrapper for PushWard Notifications."""
    service_name: str
    requirements: Incomplete
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    image_size: Incomplete
    title_maxlen: int
    body_maxlen: int
    attachment_support: bool
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    level: Incomplete
    level_map: Incomplete
    volume: Incomplete
    ack: Incomplete
    repeat: Incomplete
    expire: Incomplete
    supplemental_url: Incomplete
    subtitle: Incomplete
    thread_id: Incomplete
    collapse_id: Incomplete
    snooze: Incomplete
    encryption_key: Incomplete
    e2ee: Incomplete
    def __init__(self, apikey: str, level: str | None = None, info: str | None = None, success: str | None = None, warning: str | None = None, failure: str | None = None, volume: float | str | None = None, ack: bool | str | None = None, repeat: int | str | None = None, expire: int | str | None = None, supplemental_url: str | None = None, subtitle: str | None = None, thread_id: str | None = None, collapse_id: str | None = None, snooze: list[int] | str | None = None, encryption_key: str | None = None, e2ee: bool | str | None = None, **kwargs: Any) -> None:
        """Initialize PushWard Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform PushWard Notification."""
    def _encrypt_payload(self, payload: dict[str, Any]) -> str:
        """Move the notification text out of payload into a pw1 envelope."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def runtime_deps() -> tuple[str, ...]:
        """Return optional runtime dependency package names."""
