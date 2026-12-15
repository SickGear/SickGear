from .commonmark import commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_index_backtick_runs as commonmark_index_backtick_runs
from _typeshed import Incomplete
from collections import Counter
from collections.abc import Generator
from html.parser import HTMLParser

LIST_DEPTH_MAX: int
BLOCKQUOTE_DEPTH_MAX: int
MAX_FRAME_DEPTH: int
HTML_NEWLINE_RE: Incomplete

class _Marker(str):
    """Identify converter-generated structure."""
class _ListMarker(_Marker):
    """Identify a generated list marker."""
class _QuoteMarker(_Marker):
    """Identify a generated quote prefix."""
class _ListIndent(_Marker):
    """Identify list continuation indentation."""

class _ParaBreak:
    """Represent a paragraph boundary and its prefix."""
    __slots__: Incomplete
    prefix: Incomplete
    in_quote: Incomplete
    def __init__(self, prefix: str = '', in_quote: bool = False) -> None:
        """Initialize a paragraph boundary."""

def default_frame():
    """Build the default settings for a new or empty frame stack."""

class HTMLConverter(HTMLParser):
    """An HTML to plain text converter tuned for email messages."""
    BLOCK_TAGS: Incomplete
    IGNORE_TAGS: Incomplete
    WS_TRIM: Incomplete
    BLOCK_END: Incomplete
    _do_store: bool
    _pre_depth: int
    _result: Incomplete
    converted: str
    def __init__(self, **kwargs) -> None:
        """Initialize the HTML converter."""
    def close(self) -> None:
        """Finalize the converted content."""
    def _finalize(self, result) -> Generator[Incomplete]:
        '''Join text fragments and collapse repeated block endings.

        For example, ``[{be}, " Hello ", {be}, {be}, " World!"]`` becomes
        ``"
Hello
World!"``.
        '''
    def handle_data(self, data, *args, **kwargs) -> None:
        """Store our data if it is not on the ignore list."""
    def handle_starttag(self, tag, attrs) -> None:
        """Process our starting HTML Tag."""
    def handle_endtag(self, tag) -> None:
        """Edge case handling of open/close tags."""

class HTMLMarkdownConverter(HTMLConverter):
    """Convert HTML to notification-friendly CommonMark.

    Plugins may adapt this output to their own Markdown dialects.
    """
    BLOCK_TAGS: Incomplete
    _PARA_LIKE_TAGS: Incomplete
    PARA_BREAK: Incomplete
    MARKDOWN_ESCAPE: Incomplete
    _ORDERED_MARKER_RE: Incomplete
    _BULLET_MARKER_RE: Incomplete
    _THEMATIC_BREAK_RE: Incomplete
    _CELL_WHITESPACE_RUN: Incomplete
    HREF_ESCAPE: Incomplete
    _HREF_CONTROL_CHARS: Incomplete
    _HREF_SCHEME: Incomplete
    _UNSAFE_HREF_SCHEMES: Incomplete
    _ASCII_WHITESPACE: str
    _indent_cache: Incomplete
    _quote_prefix_cache: Incomplete
    _tag_open_counts: Incomplete
    _content_seq: int
    _stack: Incomplete
    def __init__(self, **kwargs) -> None:
        """Initialize the HTML-to-Markdown converter."""
    def _make_frame(self, tag, **overrides):
        """Create a frame from the current context."""
    def _indent(self, depth):
        """Return cached indentation for a list depth."""
    def _quote_prefix(self, depth):
        """Return the prefix for a quote depth."""
    def _continuation_prefix(self, ctx):
        """Return the prefix that any continuation line must carry."""
    def _write_boundary(self, ctx, strong: bool = False) -> None:
        """Append a line break or a nesting-aware paragraph break."""
    def _open_line_boundary(self, ctx, strong: bool = False) -> None:
        """Start a block unless a structural marker owns the line."""
    def _emit(self, text) -> None:
        """Append content and advance the empty-span sequence counter."""
    def _push_frame(self, frame):
        """Push a frame, returning whether the depth limit accepted it.

        ``True`` means the frame and tag counter were stored. ``False`` means
        the depth cap rejected it. Delimiter-producing callers must emit only
        after a successful push or their Markdown would remain unmatched.
        """
    def _pop_to(self, tag):
        """Pop through the nearest match and report whether one existed."""
    def _close_emphasis_frame(self, frame) -> None:
        """Close an emphasis frame, dropping it if it collected no content."""
    @staticmethod
    def _escape_cell_pipes(text):
        """Escape cell delimiters outside CommonMark code spans."""
    def _close_cell_frame(self, frame) -> None:
        """Capture a completed table cell and store its text."""
    def _close_pre_frame(self, ctx, tag) -> None:
        """Render a completed code/pre/samp frame's buffered content."""
    def _close_row_frame(self, frame) -> None:
        """Render a completed table row as a Markdown pipe-table line."""
    def _close_table_frame(self, table_frame=None) -> None:
        """Emit the paragraph boundary that follows a completed table."""
    def _close_stale_cell(self) -> None:
        """Close a stale cell hidden beneath malformed inline frames."""
    def _close_stale_row(self) -> None:
        """Finalize an unterminated row before its table advances."""
    def close(self) -> None:
        """Recover any frames left open at end-of-document, then finalize."""
    @staticmethod
    def _longest_backtick_run(text):
        """Return the longest consecutive backtick run."""
    def _finalize(self, result) -> Generator[Incomplete]:
        """Combine tokens into normalized Markdown lines."""
    def _escape_line_start(self, content):
        """Escape text that could become block syntax."""
    def handle_data(self, data, *args, **kwargs) -> None:
        """Store escaped text for the current context."""
    def handle_starttag(self, tag, attrs) -> None:
        """Handle an opening HTML tag."""
    def handle_endtag(self, tag) -> None:
        """Handle a closing HTML tag."""

class HTMLTagReducer(HTMLParser):
    '''Rewrite HTML so it only uses a small set of tags.

    This holds the parts every reducer shares. A subclass sets the class
    attributes below and handles its own extra tags in ``_start()``,
    ``_end()`` and ``_text()``, passing anything else back up here.

    - Tags in ``INLINE_MAP`` are written as the tag they map to.
    - Headings become bold text on their own line.
    - List items become "- " (or "1. ") lines and table rows become
      lines with cells split by " | ".
    - Images are replaced by their alt text.
    - Anything inside a ``SKIP_TAGS`` tag is hidden.
    - Any other tag is dropped and only its text is kept.
    - Every opened tag is closed, so the result is always balanced.
    '''
    INLINE_MAP: dict[str, str]
    HEADINGS: tuple[str, ...]
    SKIP_TAGS: tuple[str, ...]
    LAYOUT_TAGS: tuple[str, ...]
    LINE_BREAK: str
    TEXT_MAP: dict[int, str]
    def __init__(self) -> None: ...
    out: list[str]
    open_tags: list[tuple[str, str]]
    open_count: Counter[str]
    lists: list[int | None]
    skip: int
    cells: int
    after_layout: bool
    def reset(self) -> None:
        """Clear the parser and every piece of reducer state."""
    def _line(self) -> None:
        """Start a new line unless we are already on an empty one."""
    def _open(self, source: str, tag: str, attrs: str = '') -> None:
        """Write a supported tag and remember it so it gets closed."""
    def _close(self, source: str) -> None:
        """Close ``source`` and anything opened after it."""
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Hide skipped tags; hand every other tag to ``_start()``."""
    def _start(self, tag: str, values: dict[str, str | None]) -> None:
        """Write the markup for an opening tag.

        - ``values`` holds the tag's attributes by name.
        """
    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Treat ``<br />`` style tags like their opening tag."""
    def handle_endtag(self, tag: str) -> None:
        """Show content again after a skipped tag; else call ``_end()``."""
    def _end(self, tag: str) -> None:
        """Close a tag and end its line when it needs one."""
    def handle_data(self, data: str) -> None:
        """Write text unless it sits inside a skipped tag."""
    def _text(self, data: str) -> None:
        """Write text, keeping the line breaks written inside it."""
    def _write(self, data: str) -> None:
        """Write one stretch of text with its special characters escaped."""
    def reduce(self, html: str) -> str:
        """Return ``html`` rewritten with only the supported tags."""
