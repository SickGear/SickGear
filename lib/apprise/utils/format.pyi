from _typeshed import Incomplete
from apprise.common import NotifyFormat as NotifyFormat

PUNCTUATION_CHARS: str
PUNCT_SPLIT_PATTERN: Incomplete
HTML_ENTITY_MAXLEN: Incomplete
HTML_TAG_STOP_RE: Incomplete

def html_tag_end(text: str, start: int, end: int | None = None) -> int:
    """Return where the tag opened at ``start`` ends, or -1 if unclosed.

    A ``>`` inside a quoted attribute value does not end the tag.
    """
def html_adjust(text: str, window_start: int, split_at: int) -> int:
    """Move a split before any HTML entity it would divide.

    For example, a split inside ``&nbsp;`` moves back to ``&`` so the next
    chunk receives the complete entity.
    """
def html_tag_adjust(text: str, window_start: int, split_at: int, window_end: int | None = None) -> int:
    """Move a split out of an HTML tag.

    A tag may contain spaces, so a soft split can land inside it:
      - Move before ``<`` so the tag goes to the next chunk.
      - If the tag opens the chunk, move after ``>`` when it still fits.

    Returns the adjusted split, or the original one when neither fits.
    """
def markdown_adjust(text: str, window_start: int, split_at: int) -> int:
    """Move a split left when it cuts a Markdown or Chat link.

    Protected forms are ``[label](url)``, ``![alt](url)``, and
    ``<url|label>``. The scan looks backward for an opener and at most one
    window forward for its closer, keeping adjustment work linear.

    Returns the original split or the construct's opening position.
    """
def smart_split(text: str, limit: int, body_format: NotifyFormat) -> list[str]:
    """Split text within ``limit``, preferring natural boundaries.

    Priority             Boundary
    -------------------  ---------------------------------------
    1                    Newline
    2                    Space or tab
    3                    Punctuation followed by whitespace
    4                    Hard character limit

    HTML avoids splitting entities. Markdown additionally protects common
    link constructs when they can fit within a chunk.
    """
