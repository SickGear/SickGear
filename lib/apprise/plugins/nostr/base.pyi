from ...attachment.base import AttachBase as AttachBase
from ...common import NotifyFormat as NotifyFormat, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ...exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ...utils.http import is_secure_http_url as is_secure_http_url, read_bounded_response as read_bounded_response
from ...utils.parse import is_hostname as is_hostname, parse_list as parse_list
from ...utils.socket import AppriseSocketError as AppriseSocketError
from ..base import NotifyBase as NotifyBase
from .crypto import IS_HEX_KEY as IS_HEX_KEY, NOSTR_CRYPTOGRAPHY_SUPPORT as NOSTR_CRYPTOGRAPHY_SUPPORT, NostrKey as NostrKey, SECP256K1_N as SECP256K1_N, bech32_encode as bech32_encode, decode_key as decode_key, encrypt_file as encrypt_file, gift_wrap as gift_wrap, is_public_key as is_public_key, nip04_encrypt as nip04_encrypt, rumor as rumor, verify_event as verify_event
from .relay import NostrRelay as NostrRelay
from _typeshed import Incomplete
from typing import Any

class NostrMode:
    """The ways a direct message can be sent."""
    NIP17: str
    NIP04: str

NOSTR_MODES: Incomplete
NOSTR_DEFAULT_RELAYS: Incomplete
NOSTR_DEFAULT_BLOSSOM: str
NOSTR_KIND_NOTE: int
NOSTR_KIND_NIP04: int
NOSTR_KIND_CHAT: int
NOSTR_KIND_FILE: int
NOSTR_KIND_INBOX_RELAYS: int
NOSTR_KIND_BLOSSOM_SERVERS: int
NOSTR_KIND_BLOSSOM_AUTH: int
NOSTR_UPLOAD_AUTH_EXPIRY: int
NOSTR_MAX_INBOX_RELAYS: int
NOSTR_MAX_RESPONSE: int
NOSTR_MAX_URL_LENGTH: int
IS_NIP05: Incomplete
IS_RELAY: Incomplete

def normalize_relay(value: str) -> str | None:
    """Return ``value`` as a relay URL, or None if it is not one."""

class NotifyNostr(NotifyBase):
    """A wrapper for Nostr Notifications."""
    service_name: str
    requirements: Incomplete
    service_url: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    request_rate_per_sec: int
    notify_format: Incomplete
    title_maxlen: int
    body_maxlen: int
    storage_mode: Incomplete
    default_cache_expiry_sec: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    key: Incomplete
    mode: Incomplete
    relays: Incomplete
    blossom: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, secret_key: str | None = None, targets: Any | None = None, mode: str | None = None, relay: Any | None = None, blossom: str | None = None, **kwargs: Any) -> None:
        """Initialize Nostr Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, **kwargs: Any) -> bool:
        """Perform Nostr Notification."""
    def _send_note(self, body: str, attach: list[AttachBase] | None) -> bool:
        """Post a public note (kind 1)."""
    def _send_nip04(self, pubkey: str, body: str, links: tuple[list[str], list[list[str]]]) -> bool:
        """Send an older style NIP-04 direct message to ``pubkey``."""
    def _send_nip17(self, pubkey: str, body: str, files: list[dict[str, Any]]) -> bool:
        """Send a private NIP-17 direct message to ``pubkey``."""
    def _publish(self, relays: list[str], events: list[dict[str, Any]], public_only: bool = False) -> bool:
        """Send ``events`` to each relay; True if each reached one.

        Set ``public_only`` for relays taken from someone's relay list.
        """
    def _lookup(self, kind: int, pubkey: str) -> tuple[dict[str, Any] | None, bool]:
        """Return the newest signed event of ``kind`` from ``pubkey``.

        The second value is False when no relay could be asked at all.
        """
    def _lookup_tags(self, kind: int, pubkey: str, name: str) -> list[str] | None:
        """Return the values of each ``name`` tag in a looked up list.

        None is returned when no relay could be asked.
        """
    def _inbox_relays(self, pubkey: str) -> list[str] | None:
        """Return the relays ``pubkey`` reads direct messages from.

        An empty list means none are listed; None means the lookup failed.
        """
    def _blossom_server(self) -> str:
        """Return the Blossom server attachments are uploaded to."""
    def _resolve(self, target: str) -> str | None:
        """Return the public key (hex) for a recipient."""
    def _upload_links(self, attach: list[AttachBase] | None) -> tuple[list[str], list[list[str]]] | None:
        """Upload attachments; return their URLs and imeta tags."""
    def _upload_files(self, attach: list[AttachBase] | None) -> list[dict[str, Any]] | None:
        """Encrypt and upload attachments for NIP-17 file messages."""
    def _read(self, attachment: AttachBase) -> bytes | None:
        """Return the contents of ``attachment``, or None."""
    def _upload(self, data: bytes, mimetype: str) -> dict[str, Any] | None:
        """Upload ``data`` to our Blossom server; return its details."""
    @property
    def url_identifier(self) -> tuple[str, str]:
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
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
    @staticmethod
    def runtime_deps() -> tuple[str, ...]:
        """Return optional runtime dependency package names."""
