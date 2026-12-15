from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ..conversion import HTMLTagReducer as HTMLTagReducer, commonmark_emphasis_run as commonmark_emphasis_run, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_match_emphasis as commonmark_match_emphasis, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from ..utils.templates import TemplateType as TemplateType, apply_template as apply_template
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from collections.abc import Generator
from typing import Any

TELEGRAM_IMAGE_XY: Incomplete
TELEGRAM_MEDIA_GROUP_MIN: int
TELEGRAM_MEDIA_GROUP_MAX: int
TELEGRAM_PHOTO_MAX_BYTES: int
TELEGRAM_FILE_MAX_BYTES: int
IS_CHAT_ID_RE: Incomplete

class TelegramMarkdownVersion:
    """Telegram Markdown Version."""
    ONE: str
    TWO: str

TELEGRAM_MARKDOWN_VERSION_MAP: Incomplete
TELEGRAM_MARKDOWN_VERSIONS: Incomplete

class TelegramContentPlacement:
    """The Telegram Content Placement."""
    BEFORE: str
    AFTER: str

TELEGRAM_CONTENT_PLACEMENT: Incomplete
TELEGRAM_HTML_BR: str
TELEGRAM_HTML_INLINE_MAP: Incomplete
TELEGRAM_HTML_HEADINGS: Incomplete
TELEGRAM_HTML_BLOCKS: Incomplete
TELEGRAM_HTML_SKIP: Incomplete
TELEGRAM_HTML_LOOSE_ENTITY_RE: Incomplete
TELEGRAM_HTML_SPACES: Incomplete

class TelegramHTMLReducer(HTMLTagReducer):
    '''Rewrite HTML so it only uses the markup Telegram accepts.

    - b, i, u, s, spoilers, a href, code, pre, blockquote and tg-emoji
      are kept; strong, em, ins, strike and del become b, i, u and s.
    - Headings become bold text on their own line.
    - List items become "- " (or "1. ") lines and table rows become
      lines with cells split by " | ".
    - <br> and block tags become new lines.
    - Formatting is dropped inside code, and quotes are never nested,
      because Telegram rejects both.
    - Any other tag is dropped and only its text is kept.
    - Every opened tag is closed, so the result is always balanced.
    '''
    INLINE_MAP = TELEGRAM_HTML_INLINE_MAP
    HEADINGS = TELEGRAM_HTML_HEADINGS
    SKIP_TAGS = TELEGRAM_HTML_SKIP
    LINE_BREAK = TELEGRAM_HTML_BR
    TEXT_MAP = TELEGRAM_HTML_SPACES
    has_text: bool
    checked: int
    def reset(self) -> None:
        """Clear the reducer state, including the line tracking."""
    def _is_open(self, tag: str) -> bool:
        """Return True when Telegram tag ``tag`` is currently open."""
    def _line(self) -> None:
        """Start a new line unless the current one has no text yet."""
    def _break(self) -> None:
        """End the current line, dropping spaces left at its end."""
    def _start(self, tag: str, values: dict[str, str | None]) -> None:
        """Map an opening tag to Telegram markup."""
    def _end(self, tag: str) -> None:
        """Close a tag and add any line break it implies."""
    def _text(self, data: str) -> None:
        """Write text with its special characters escaped."""
    def reduce(self, html: str) -> str:
        """Return ``html`` rewritten for Telegram."""

class TelegramMediaKind:
    """How an attachment is sent when album mode is enabled."""
    PHOTO: str
    VIDEO: str
    SINGLE: str

class TelegramGroupResult:
    """Possible results from an album upload."""
    OK: str
    RETRY: str
    FAIL: str

class NotifyTelegram(NotifyBase):
    """A wrapper for Telegram Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_format: Incomplete
    notify_url: str
    attachment_support: bool
    image_size: Incomplete
    body_maxlen: int
    telegram_caption_maxlen: int
    title_maxlen: int
    request_rate_per_sec: float
    max_telegram_template_size: int
    storage_mode: Incomplete
    templates: Incomplete
    mime_lookup: Incomplete
    __telegram_escape_html_entries: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    bot_token: Incomplete
    markdown_ver: Incomplete
    silent: Incomplete
    preview: Incomplete
    album: Incomplete
    content: Incomplete
    topic: Incomplete
    detect_owner: Incomplete
    targets: Incomplete
    include_image: Incomplete
    template: Incomplete
    tokens: Incomplete
    def __init__(self, bot_token, targets, detect_owner: bool = True, include_image: bool = False, silent=None, preview=None, album: bool = False, topic=None, content=None, mdv=None, template=None, tokens=None, **kwargs) -> None:
        """Initialize Telegram Object."""
    def send_media(self, target: tuple, notify_type: NotifyType, payload: dict | None = None, attach: AttachBase | str | None = None, document: bool = False) -> bool:
        """Upload an attachment, or the notify type image, to Telegram."""
    def detect_bot_owner(self):
        """Takes a bot and attempts to detect it's chat id from that."""
    _TELEGRAM_STRICT_CHARS: str
    _TELEGRAM_V1_ESCAPABLE: str
    _TELEGRAM_RESERVED_FULL: Incomplete
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Adapt a declared body to Telegram's own markup.

        - HTML is reduced to the tags Telegram accepts.
        - CommonMark becomes the configured Telegram Markdown.
        """
    @classmethod
    def _commonmark_to_telegram(cls, body, strict: bool = False):
        """Translate CommonMark to Telegram Markdown v1 or v2.

        CommonMark     Markdown v1     MarkdownV2
        -------------  --------------  --------------------
        # heading      *heading*       *heading* (no heading syntax here)
        **bold**       *bold*          *bold*
        *italic*       _italic_        _italic_
        `code`         `code`          `code`
        [l](<u>)       [l](u)          [l](u)
        ||spoiler||    unchanged       ||spoiler||
        \\*            known escapes   all reserved escapes

        Both versions normalize links. MarkdownV2 also applies its stricter
        reserved-character escaping pass, and keeps a balanced spoiler span.
        """
    def _attachment_send_index(self, total: int) -> int:
        """Place the attachment on the last call for content=before.

        This lets split text arrive before an attachment that should visually
        precede its caption; other placements use the first call.
        """
    def _build_send_calls(self, body=None, title=None, body_format=None, body_passthrough=None, **kwargs) -> Generator[Incomplete, Incomplete]:
        """Bypass the framework's split/format pipeline for Rich Message
        templates.

        Body and title are template substitution tokens there, not text
        to be amalgamated, format-converted, or length-split the way a
        normal message is. Everything else is left to the framework.
        """
    def send(self, body, title: str = '', notify_type=..., attach=None, body_format=None, body_passthrough=None, **kwargs):
        """Perform Telegram Notification."""
    def _album_kind(self, attachment: AttachBase) -> str:
        """Choose album or single-message delivery for an attachment."""
    def _send_media_group(self, target: tuple, batch: list, kinds: list, payload: dict | None = None) -> str:
        """Upload a batch of attachments as one Telegram album."""
    def _send_album_item(self, target: tuple, notify_type: NotifyType, attachment: AttachBase, kind: str, payload: dict) -> bool:
        """Send one attachment on its own while album mode is enabled."""
    def _send_album_attachments(self, target: tuple, notify_type: NotifyType, attach: AppriseAttachment, payload: dict | None = None) -> bool:
        """Send supported attachments in Telegram albums."""
    def _send_attachments(self, target: tuple, notify_type: NotifyType, attach: AppriseAttachment, payload: dict | None = None) -> bool:
        """Sends our attachments."""
    def _gen_rich_payload(self, body, title, notify_type):
        """Generates and validates our Rich Message 'blocks' content from
        our configured template.

        Returns the parsed InputRichMessage dictionary, or False if the
        template could not be loaded, read, parsed, or validated.
        """
    def _send_rich_message(self, body, title, notify_type, attach=None):
        """Sends a Telegram Rich Message (built from our configured
        template) to every target, followed by any attachments exactly as
        they would be sent for a normal notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url, **kwargs):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
