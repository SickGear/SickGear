from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_hostname as is_hostname, is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

class SparetextMode:
    """Tracks the Sparetext server a URL sends through."""
    CLOUD: str
    PRIVATE: str

SPARETEXT_MODES: Incomplete
SPARETEXT_HTTP_ERROR_MAP: Incomplete
IS_INTERNATIONAL: Incomplete
IS_SPARETEXT_APIKEY: Incomplete
IS_SPARETEXT_HOST: Incomplete
SPARETEXT_MEDIA_TYPES: Incomplete

class NotifySparetext(NotifyBase):
    """A wrapper for Sparetext Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    cloud_url: str
    api_path: str
    attachment_support: bool
    default_batch_size: int
    media_per_text: int
    media_max_size_bytes: int
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    mode: Incomplete
    apikey: Incomplete
    device: Incomplete
    batch: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey: str | None = None, targets: Any | None = None, device: str | None = None, batch: bool | None = None, mode: str | None = None, **kwargs: Any) -> None:
        """Initialize Sparetext Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: Any | None = None, **kwargs: Any) -> bool:
        """Perform Sparetext Notification."""
    def _upload(self, attachment: AttachBase, position: int) -> str | bool | None:
        """Upload the picture at ``position`` and return its id, ``None`` if
        it was ignored or ``False`` on failure."""
    def _send(self, url: str, data: Any, content_type: str, name: str, idempotency_key: str | None = None) -> tuple[bool, dict[str, Any]]:
        """POST ``data`` to Sparetext ``url`` and return whether it was
        accepted, with the answer it gave."""
    @property
    def api_url(self) -> str:
        """Return the address of the Sparetext API this URL sends through."""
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
