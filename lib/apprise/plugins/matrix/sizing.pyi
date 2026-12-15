from ...common import NotifyFormat as NotifyFormat
from .e2ee import predict_megolm_ciphertext_len as predict_megolm_ciphertext_len
from _typeshed import Incomplete

MATRIX_EVENT_BYTE_LIMIT: int
MATRIX_EVENT_SAFETY_MARGIN: int
MATRIX_CONTENT_JSON_OVERHEAD: int
MATRIX_E2EE_KEY_LEN: int
MATRIX_DEVICE_ID_FALLBACK_BYTES: int
MATRIX_E2EE_ENVELOPE_STRUCTURAL_BYTES: Incomplete
effective_body_maxlen: Incomplete

def utf8_char_len(ch):
    """Return the UTF-8 byte length of a single character."""
def sanitize_text(text):
    """Replace lone UTF-16 surrogates so text can be UTF-8 encoded.

    Sanitizing before sizing keeps the calculation aligned with delivery.
    """
def rstrip_end(text):
    """Find the end of ``text.rstrip()`` without copying the input."""
def strip_bounds(text):
    """Find the bounds of ``text.strip()`` without copying the input."""
def json_char_bytes(ch):
    """Return a character's UTF-8 cost after JSON string escaping."""
def max_byte_budget(cost_fn, byte_budget, ceiling):
    """Find the largest input accepted by a non-decreasing cost function."""
def fit_char_limit(body, byte_budget, cost_fn):
    """Return a character limit safe for every chunk in ``body``.

    A linear sliding window protects dense regions rather than averages.
    """
def payload_budget(asset, title_len, body_len):
    """Mirror the asset payload cap using lengths only.

    The asset still applies the authoritative cap to the original strings.
    """
def payload_preview(asset, body, title):
    """Build the bounded, normalized preview used for event sizing."""
def device_id_overhead_bytes(device_id):
    """Return a device ID's JSON byte cost or a conservative fallback."""
def title_overhead_bytes(title, body_format, escape_html):
    """Return the JSON byte cost added by Matrix title wrappers."""
def wire_cost(content_bytes, body_format, e2ee_capable, title_bytes, device_id):
    """Estimate a chunk's final Matrix event size."""
def body_char_limit(body, title, body_format, e2ee_capable, device_id, escape_html):
    """Calculate the safe Matrix body limit for one notification."""
