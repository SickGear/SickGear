from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyType as NotifyType
from ..utils.parse import URL_PATH_SAFE_CHARS as URL_PATH_SAFE_CHARS
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

IPP_TAG_OPERATION: int
IPP_TAG_END: int
IPP_TAG_NAME: int
IPP_TAG_URI: int
IPP_TAG_CHARSET: int
IPP_TAG_LANGUAGE: int
IPP_TAG_MIMETYPE: int
IPP_OP_PRINT_JOB: int
IPP_REQUEST_ID: int
IPP_STATUS_ERROR: int
IPP_STATUS_ERROR_MAP: Incomplete
PDF_PAGE_WIDTH: int
PDF_PAGE_HEIGHT: int
PDF_MARGIN: int
PDF_FONT_SIZE: int
PDF_LEADING: int
PDF_COLUMNS: int
PDF_ROWS: int
PDF_ESCAPE: Incomplete

class NotifyIPP(NotifyBase):
    """A wrapper for IPP Printer Notifications."""
    service_name: Incomplete
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    request_rate_per_sec: int
    default_port: int
    default_path: str
    templates: Incomplete
    template_tokens: Incomplete
    path: Incomplete
    printers: Incomplete
    def __init__(self, **kwargs: Any) -> None:
        """Initialize IPP Printer Object."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, **kwargs: Any) -> bool:
        """Perform IPP Printer Notification."""
    def _print(self, path: str, document: bytes, mimetype: str, job_name: str) -> bool:
        """Send ``document`` to the printer at ``path`` as one print job."""
    def _post(self, path: str, payload: bytes, headers: dict[str, str]) -> tuple[int, bytes] | None:
        """Post ``payload`` to ``path`` and return the HTTP status and body.

        ``None`` is returned when the printer could not be reached.
        """
    def _document(self, title: str, body: str) -> tuple[bytes, str]:
        """Return the message as a printable document and its file type."""
    @staticmethod
    def _pdf(title: str, body: str) -> bytes:
        """Return ``title`` and ``body`` laid out as a plain PDF document."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
