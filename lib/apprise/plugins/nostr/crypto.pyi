from _typeshed import Incomplete
from typing import Any

NOSTR_CRYPTOGRAPHY_SUPPORT: bool
SECP256K1_P: int
SECP256K1_N: int
SECP256K1_G: Incomplete
BECH32_CHARSET: str
IS_HEX_KEY: Incomplete
IS_HEX_SIG: Incomplete
NOSTR_TIMESTAMP_JITTER: Incomplete
Point = tuple[int, int] | None

def _point_add(p1: Point, p2: Point) -> Point:
    """Return the sum of two curve points."""
def _point_mul(point: Point, scalar: int) -> Point:
    """Return ``point`` added to itself ``scalar`` times."""
def _lift_x(x: int) -> Point:
    """Return the curve point with an even y for ``x``, or None."""
def _tagged_hash(tag: str, data: bytes) -> bytes:
    """Return the BIP-340 tagged SHA-256 hash of ``data``."""
def _bytes32(value: int) -> bytes:
    """Return ``value`` as 32 big-endian bytes."""
def _bech32_polymod(values: list[int]) -> int:
    """Return the bech32 checksum state for ``values``."""
def _bech32_hrp_expand(hrp: str) -> list[int]:
    """Return the prefix (npub, nsec) in the form the checksum uses."""
def _convert_bits(data: bytes, from_bits: int, to_bits: int, pad: bool) -> list[int] | None:
    """Regroup ``data`` from ``from_bits`` to ``to_bits`` sized values."""
def bech32_encode(hrp: str, data: bytes) -> str:
    """Return ``data`` as a bech32 string starting with ``hrp``."""
def bech32_decode(value: str) -> tuple[str, bytes] | None:
    """Return the prefix and bytes held in a bech32 string, or None."""
def decode_key(value: Any, hrp: str) -> str | None:
    """Return a key in hex from 64 hex characters or a bech32 ``hrp``."""
def is_public_key(pubkey: str) -> bool:
    """Return True if ``pubkey`` (hex) is a usable point on the curve."""
def event_id(event: dict[str, Any]) -> str:
    """Return the NIP-01 id of ``event``."""
def verify_event(event: Any) -> bool:
    """Return True if ``event`` has a valid id and signature."""

class NostrKey:
    """A secp256k1 key pair used to sign Nostr events."""
    __slots__: Incomplete
    secret: Incomplete
    public_key: Incomplete
    signing_secret: Incomplete
    def __init__(self, secret: int | None = None) -> None:
        """Load ``secret``, or make a new random key when it is None."""
    def sign(self, kind: int, content: str, tags: list[list[str]] | None = None, created_at: int | None = None) -> dict[str, Any]:
        """Return a new signed event."""
    def shared_x(self, pubkey: str) -> bytes:
        """Return the ECDH shared x coordinate with ``pubkey``."""
    def conversation_key(self, pubkey: str) -> bytes:
        """Return the NIP-44 conversation key shared with ``pubkey``."""

def rumor(pubkey: str, kind: int, content: str, tags: list[list[str]] | None = None, created_at: int | None = None) -> dict[str, Any]:
    """Return an unsigned event with its id filled in."""
def _nip44_padded_len(length: int) -> int:
    """Return the NIP-44 padded size for a ``length`` byte message."""
def nip44_encrypt(plaintext: str, conversation_key: bytes, nonce: bytes | None = None) -> str:
    """Return ``plaintext`` encrypted with NIP-44 version 2."""
def nip04_encrypt(plaintext: str, shared_x: bytes) -> str:
    """Return ``plaintext`` encrypted the older NIP-04 way."""
def encrypt_file(data: bytes) -> tuple[bytes, str, str]:
    """Return ``data`` encrypted with AES-256-GCM, its key and nonce."""
def gift_wrap(sender: NostrKey, pubkey: str, message: dict[str, Any]) -> dict[str, Any]:
    """Return ``message`` sealed and gift wrapped for ``pubkey``."""
