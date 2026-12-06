from .. import exception as exception
from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..utils.parse import parse_list as parse_list
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

ONEBOT_HTTP_ERROR_MAP: Incomplete
IS_TARGET: Incomplete
ONEBOT_MEDIA_SEGMENTS: Incomplete

class NotifyOneBot(NotifyBase):
    """Send QQ notifications through a OneBot 11 server."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    request_rate_per_sec: int
    attachment_support: bool
    notify_format: Incomplete
    title_maxlen: int
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    users: Incomplete
    groups: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str | None = None, targets: Any | None = None, **kwargs: Any) -> None:
        """Initialize a OneBot notification."""
    def _post(self, action: str, payload: dict[str, Any]) -> bool:
        """Run one OneBot action and report whether it succeeded."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: AppriseAttachment | None = None, **kwargs: Any) -> bool:
        """Send text and attachments to each OneBot target."""
    def __len__(self) -> int:
        """Return the number of targets for this notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Return the settings that identify this server connection.

        Targets are excluded so delivery can be tracked per destination.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Return a OneBot URL for the current settings and targets."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse a OneBot URL into constructor arguments."""
