from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

KAKAOTALK_HTTP_ERROR_MAP: Incomplete
KAKAOTALK_ME: str

class NotifyKakaoTalk(NotifyBase):
    """A wrapper for KakaoTalk Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    token_url: str
    notify_me_url: str
    notify_friend_url: str
    body_maxlen: int
    title_maxlen: int
    notify_format: Incomplete
    storage_mode: Incomplete
    token_expiry: int
    token_expiry_edge: int
    default_link: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    client_id: Incomplete
    refresh_token: Incomplete
    client_secret: Incomplete
    link: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, client_id: str | None = None, refresh_token: str | None = None, client_secret: str | None = None, targets: Any | None = None, link: str | None = None, **kwargs: Any) -> None:
        """Initialize KakaoTalk Object."""
    def login(self) -> str | None:
        """Trade our refresh token for an access token."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform KakaoTalk Notification."""
    def _fetch(self, url: str, payload: dict[str, str], headers: dict[str, str] | None = None, name: str = 'notification', throttle: bool = True) -> tuple[bool, dict[str, Any]]:
        """POST helper shared by the token and message calls."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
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
