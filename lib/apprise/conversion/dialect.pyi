from ..common import NotifyFormat as NotifyFormat
from ..utils.format import HTML_ENTITY_MAXLEN as HTML_ENTITY_MAXLEN, html_tag_end as html_tag_end
from .commonmark import commonmark_materialize_repair as commonmark_materialize_repair, commonmark_repair_chunk as commonmark_repair_chunk, commonmark_scan_closer_runs as commonmark_scan_closer_runs, commonmark_scan_repair_region as commonmark_scan_repair_region
from _typeshed import Incomplete
from collections.abc import Sequence
from typing import Callable

_COMMONMARK_MARKUP_RE: Incomplete
_VERIFY_SCAN_UPWARD_PROBES: int
_VERIFY_SCAN_DOWNWARD_PROBES: int

def _longest_fitting_prefix(body, offset, limit, dialect_convert, pending):
    """Return the longest fitting conversion, consumed length, and state.

    Search from ``offset`` while using the remaining body as repair lookahead.
    The consumed length is relative to ``offset`` for easy cursor advancement.
    """
def _html_safe_cuts(body: str) -> list[int]:
    """Return cut positions outside HTML tags and entities.

    The end of ``body`` is always included.
    """
def _longest_fitting_cut(body: str, offset: int, limit: int, dialect_convert: Callable[[str], str], cuts: Sequence[int]) -> tuple[str, int, Sequence[int]]:
    """Return the longest converted prefix ending at one of ``cuts``.

    Nothing is repaired. The shortest prefix is returned when none fit,
    ensuring the caller always makes progress.
    """
def split_dialect_chunk(body: str, limit: int, dialect_convert: Callable[[str], str], body_format: NotifyFormat | None = None) -> list[str]:
    """Split converted content into pieces within ``limit``.

    The converter must be deterministic and generally preserve input order.
    CommonMark is repaired around cuts; HTML keeps tags and entities whole;
    plain text is cut as it is.
    """
def truncate_dialect_chunk(body: str, limit: int, dialect_convert: Callable[[str], str], body_format: NotifyFormat | None = None) -> str:
    """Return the longest converted prefix within ``limit``.

    HTML cuts keep tags and entities whole. Plain text is not repaired as
    markup, and all content after the cut is discarded.
    """
