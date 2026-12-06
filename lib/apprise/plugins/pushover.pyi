from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import HTMLTagReducer as HTMLTagReducer, convert_between as convert_between
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

PUSHOVER_E2EE_SUPPORT: bool
PUSHOVER_SEND_TO_ALL: str
VALIDATE_DEVICE: Incomplete
VALIDATE_GROUP: Incomplete

class PushoverPriority:
    LOW: int
    MODERATE: int
    NORMAL: int
    HIGH: int
    EMERGENCY: int

class PushoverSound:
    PUSHOVER: str
    BIKE: str
    BUGLE: str
    CASHREGISTER: str
    CLASSICAL: str
    COSMIC: str
    FALLING: str
    GAMELAN: str
    INCOMING: str
    INTERMISSION: str
    MAGIC: str
    MECHANICAL: str
    PIANOBAR: str
    SIREN: str
    SPACEALARM: str
    TUGBOAT: str
    ALIEN: str
    CLIMB: str
    PERSISTENT: str
    ECHO: str
    UPDOWN: str
    NONE: str

PUSHOVER_SOUNDS: Incomplete
PUSHOVER_PRIORITIES: Incomplete
PUSHOVER_PRIORITY_MAP: Incomplete
PUSHOVER_HTTP_ERROR_MAP: Incomplete
VALIDATE_ENCRYPTION_KEY: Incomplete
PUSHOVER_HTML_BR: str
PUSHOVER_HTML_INLINE_MAP: Incomplete
PUSHOVER_HTML_HEADINGS: Incomplete
PUSHOVER_HTML_BLOCKS: Incomplete
PUSHOVER_HTML_LITERAL: Incomplete
PUSHOVER_HTML_SKIP: Incomplete

class PushoverHTMLReducer(HTMLTagReducer):
    '''Rewrite HTML so it only uses the markup Pushover supports.

    - b, i, u, font color and a href are kept; strong, em and ins
      become b, i and u.
    - Headings become bold text on their own line.
    - List items become "- " (or "1. ") lines.
    - Paragraphs, quotes, code blocks and table rows become line breaks.
    - Any other tag is dropped and only its text is kept.
    - Every opened tag is closed, so the result is always balanced.
    '''
    INLINE_MAP = PUSHOVER_HTML_INLINE_MAP
    HEADINGS = PUSHOVER_HTML_HEADINGS
    SKIP_TAGS = PUSHOVER_HTML_SKIP
    LINE_BREAK = PUSHOVER_HTML_BR
    literal: int
    def reset(self) -> None:
        """Clear the reducer state, including the code depth."""
    def _paragraph(self) -> None:
        """Leave a blank line, or just a new line inside a list."""
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Map an opening tag to Pushover markup."""
    def _start(self, tag: str, values: dict[str, str | None]) -> None:
        """Write Pushover's own tags; pass the rest to the base."""
    def _end(self, tag: str) -> None:
        """Close a tag and add any line break it implies."""
    def _text(self, data: str) -> None:
        """Write text with its special characters escaped."""

class NotifyPushover(NotifyBase):
    """A wrapper for Pushover Notifications."""
    service_name: str
    requirements: Incomplete
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    attachment_support: bool
    body_maxlen: int
    default_pushover_sound: Incomplete
    attach_max_size_bytes: int
    attach_supported_mime_type: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    user_key: Incomplete
    invalid_targets: Incomplete
    devices: Incomplete
    groups: Incomplete
    supplemental_url: Incomplete
    supplemental_url_title: Incomplete
    sound: Incomplete
    priority: Incomplete
    interval: Incomplete
    expire: Incomplete
    encryption_key: Incomplete
    e2ee: Incomplete
    def __init__(self, user_key=None, token=None, targets=None, priority=None, sound=None, interval=None, expire=None, supplemental_url=None, supplemental_url_title=None, encryption_key=None, e2ee=None, **kwargs) -> None:
        """Initialize Pushover Object."""
    def _encrypt_field(self, plaintext, key_bytes):
        """Encrypt a single Pushover message field for E2EE.

        Implements the field-level encryption scheme from
        https://pushover.net/api#e2ee -- per field:

        1. gzip-compress the plaintext string (UTF-8)
        2. AES-256-CBC-encrypt the compressed data (random 16-byte IV,
           PKCS7 padding) using the caller-supplied 256-bit key
        3. Compute HMAC-SHA256 over (IV || ciphertext) with the same key
        4. Return base64(IV || ciphertext || HMAC)

        Raises on any crypto error; the caller must not silently fall
        back to sending plaintext when encryption fails.
        """
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Rewrite a declared body into the HTML Pushover supports.

        - Markdown is turned into HTML first (Pushover has no Markdown).
        - HTML is reduced to the few tags Pushover shows.
        - Plain text is returned unchanged.
        - A body that reduces to nothing (such as a lone ``---``) is sent
          as escaped text, since Pushover rejects an empty message.
        """
    def send(self, body, title: str = '', notify_type=..., attach=None, body_format=None, body_passthrough=None, **kwargs):
        """Perform Pushover Notification."""
    def _send(self, payload, attach=None):
        """Wrapper to the requests (post) object."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def __len__(self) -> int:
        """Returns the number of HTTP requests this instance will make.

        Devices are batched into a single call; each group requires its own.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def runtime_deps():
        """Return optional runtime dependency package names.

        E2EE support requires the ``cryptography`` package.
        """
