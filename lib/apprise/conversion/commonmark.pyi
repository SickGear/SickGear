from ..common import NotifyFormat as NotifyFormat
from ..utils.format import smart_split as smart_split
from _typeshed import Incomplete
from collections.abc import Generator

_CM_ASCII_PUNCTUATION: str
_TAB_SIZE: int
_QUOTE_UNIT: str
_LIST_MARKER_CHAR_RE: Incomplete
_FENCE_SHAPE_RE: Incomplete
_ATX_HEADING_START_RE: Incomplete
_QUOTE_START_RE: Incomplete
_THEMATIC_BREAK_RE: Incomplete
_SETEXT_UNDERLINE_RE: Incomplete
_HTML_BLOCK_TAGS: str
_HTML_RAW_TAGS: Incomplete
_HTML_RAW_TAG_CLOSE_RE: Incomplete
_HTML_BLOCK_START_RE: Incomplete
_HTML_ATTR: str
_HTML_CUSTOM_TAG_RE: Incomplete

def _match_html_block_start(line):
    '''Match the start of a CommonMark HTML block (types 1-6) at ``line``.

    Tag names are case-insensitive, while CDATA requires the exact
    ``"<![CDATA["`` opener.
    '''

_ATX_HEADING_SHAPE_RE: Incomplete
_ATX_CLOSING_SEQUENCE_RE: Incomplete
SCAN_BUDGET_MULTIPLIER: int
MAX_LINK_DEPTH: int
MIN_SCAN_ALLOWANCE: int
_AUTOLINK_SCHEME_RE: Incomplete
_COMMONMARK_LITERAL_CHARS: str

def commonmark_index_backtick_runs(text):
    '''List where every run of backticks starts, grouped by its length.

    - Lets code-span lookups jump straight to a matching run of the same
      length instead of rescanning the text.
    - Escaped backticks (``\\```) are skipped because they are plain text.

    Example: ``"a`b``c"`` returns ``{1: [1], 2: [3]}`` (one single
    backtick at index 1, one double at index 3).
    '''
def commonmark_find_backtick_run(index, start, run):
    """Find the next backtick run of an exact length at or after a position.

    - ``index`` comes from ``commonmark_index_backtick_runs()``.
    - Returns the run's start index, or ``None`` if there is no such run.

    Example: ``commonmark_find_backtick_run({1: [0, 4]}, 1, 1)`` returns
    ``4``.
    """
def _commonmark_code_spans(text):
    """Find complete backtick spans so other rewrites can skip code.

    Runs pair only within one paragraph because CommonMark resolves block
    boundaries before inline code. This prevents runs on opposite sides of a
    heading or blank line from hiding that block.
    """
def _commonmark_code_spans_in_range(text, start, end):
    """Find backtick spans within ``text[start:end]``, offset to ``text``."""
def _leading_width(line, start_col: int = 0):
    """Measure leading spaces and tabs in rendered columns."""
def _text_width(text, start_col: int = 0):
    """Measure all of ``text`` in rendered columns, expanding tabs.

    This general helper is used wherever character and rendered widths differ.
    """
def _chars_for_width(line, width, start_col: int = 0):
    """Return the leading character count needed to reach ``width`` columns.

    Character and column counts differ when indentation contains tabs.
    """
def _strip_cr(line):
    """Remove the carriage return left when splitting CRLF input."""
def _next_line(text, pos, end):
    """Return ``(line, line_end)`` for the line starting at ``pos``.

    A trailing carriage return is removed so CRLF and LF input behave alike.
    """
def _match_quote_prefix(line, quote_depth, pos: int = 0, col: int = 0):
    """Consume exactly ``quote_depth`` blockquote markers from ``line``.

    Return the ending character and column offsets, or ``None`` when markers
    are missing. A tab after ``>`` uses one marker-padding column; its
    remaining width belongs to nested content.
    """
def _scan_quote_depth(line, pos: int = 0, col: int = 0):
    """Greedily count leading blockquote markers at ``line[pos:]``.

    This direct scan has no nesting limit, and its work grows only with the
    markers present. It returns ``(depth, ending position, ending column)``.
    """
def _match_list_marker(line, pos: int = 0, col: int = 0):
    '''Match a list marker at ``line[pos:]``, up to 3 leading columns.

    The marker must end the line or precede whitespace; ``"-x"`` is plain
    text. One to four padding columns belong to the marker, while extra
    indentation belongs to its content. Returns the content position/column.
    '''
def _scan_opening_prefix(line):
    """Deterministically parse one line's leading list/quote containers.

    The direct scan avoids regex backtracking and supports any quote depth.
    List-then-quote is checked before quote-then-list. The result contains the
    quote depth, quote column, list width, and ending position and column.
    """
def _match_container(line, quote_depth, list_width):
    """Match a line against its expected quote depth and list indentation.

    Both list-then-quote and quote-then-list forms are accepted. The return
    value is the consumed character count, or ``None`` when the line exits.
    """
def _find_fence_end(text, search_from, quote_depth, list_width, fence_char, fence_len):
    """Find where a fence closes, in a single forward pass.

    A valid closer stays in the same quote/list and adds no more than three
    columns. Otherwise, an unfinished nested fence ends with its container.
    """
def _match_fence_open(rest, start_col: int = 0):
    """Check whether ``rest`` opens a valid fence.

    Return the fence character and length when indentation and its info string
    are valid. Over-indented text and backticks in a backtick info string are
    not fence openers.
    """
def _looks_like_new_block(line, require_nonempty_list_item: bool = False):
    """Return whether a line starts a block instead of paragraph text.

    Set ``require_nonempty_list_item`` when an empty list marker must remain
    part of the open paragraph instead of interrupting it.
    """

class _ContainerScanner:
    """Track nested list widths while scanning each message line once.

    Paragraph state preserves valid lazy continuations, and fenced code is
    skipped with the same closer rules used by the main span scanner.
    """
    _text: Incomplete
    _pos: int
    _stack: Incomplete
    _paragraph_open: bool
    def __init__(self, text) -> None: ...
    def width_at(self, offset):
        """Return the active list width at a non-decreasing line offset.

        Each call resumes the previous scan, keeping total work linear.
        """

def _container_drop_pos(text, search_from, quote_depth, list_width):
    """Return where a required quote/list container first stops holding.

    Blockquotes require their markers on blank lines; lists tolerate blank
    lines. Other lines must retain the full container. ``None`` means the
    container reaches the end or no container applies.
    """
def _blank_line_end(text, search_from, quote_depth, list_width):
    '''Return where a "closes at the next blank line" HTML block ends.

    Types 6 and 7 stop at the next blank line, including a line containing
    only its quote/list prefix. They also stop when their container ends.
    '''
def _commonmark_html_block_end(text, abs_rest_start, line_end, m, quote_depth, list_width):
    """Return an HTML block's end offset given its opening match.

    ``abs_rest_start`` locates the opener after any container prefix.
    Fixed terminators are searched only inside that container. Type 6 ends at
    the next blank line, and every type ends when its container ends.
    """
def _resolve_prefix_widths(text, start, quote_depth, quote_end_col, marker_width, slack_width, container_scanner):
    """Resolve one line's combined quote/list/slack column widths.

    Marker-less lines consult the shared scanner for active list indentation.
    ``extra`` is indentation beyond recognized containers and must not exceed
    three columns for headings or fences. The scanner is returned for reuse.
    """
def _commonmark_leaf_block_spans(text):
    '''Find fenced code and HTML block ranges in a single forward pass.

    The first leaf block found owns its contents, so fence-like HTML text and
    HTML-like fenced text remain literal. Type-7 HTML starts only outside an
    active paragraph. Results are ``(start, end, "fence"|"html")`` tuples.
    '''
def _commonmark_fenced_code_spans(text):
    """Find backtick and tilde fenced code blocks as ``(start, end)`` offsets.

    A thin filter over ``_commonmark_leaf_block_spans()`` -- see that
    function for why fences and HTML blocks must be resolved together in
    one pass rather than independently.
    """
def _commonmark_html_block_spans(text):
    """Find CommonMark HTML block ranges as ``(start, end)`` offsets.

    This filters types 1-7 from the shared fence and HTML scan.
    """
def commonmark_headings_to_bold(body):
    '''Turn ``# Heading`` lines into bold text.

    - For services that have bold but no headings.
    - Code blocks, code spans, and HTML are left alone.
    - List and quote prefixes such as ``> `` are kept.

    Example: ``"# Alert"`` becomes ``"**Alert**"``.
    '''
def commonmark_decode_backslash_escapes(text):
    '''Remove the backslash from escaped punctuation.

    - Use it on text that is not Markdown, such as a link URL or label.
    - Only punctuation that CommonMark allows to be escaped is changed,
      so Windows paths keep their backslashes.

    Example: ``r"a\\_b"`` becomes ``"a_b"``, but ``r"C:\\Users"`` stays
    the same.
    '''
def commonmark_escape_link_url(url):
    '''Make a Markdown link URL safe inside a ``<url|label>`` style link.

    - Removes Markdown backslash escapes.
    - ``&``, ``<`` and ``>`` become HTML entities.
    - ``|`` becomes ``%7C`` so it is not read as the label separator.

    Example: ``r"a\\|b&c"`` becomes ``"a%7Cb&amp;c"``.
    '''
def commonmark_new_scan_budget(body):
    '''Create a work limit shared by the link scanners for one message.

    - Pass the result as ``budget`` to ``commonmark_scan_angle_dest()``
      and ``commonmark_scan_paren_dest()``.
    - Each scan uses up some of it. Once it is gone, scans only look a
      short distance ahead, so a message full of broken links cannot make
      scanning slow.

    Example: ``commonmark_new_scan_budget("abc")`` returns ``[12]``.
    '''
def commonmark_open_link_label(out: list[str], link_stack: list[int]) -> bool:
    """Start buffering a link label at a ``[``.

    - Records where the label starts and adds the ``[`` to ``out``.
    - Returns ``False`` once labels nest deeper than ``MAX_LINK_DEPTH``;
      the caller then keeps the ``[`` as plain text.
    """
def commonmark_take_link_label(out: list[str], link_stack: list[int]) -> str:
    """Remove the innermost buffered link label from ``out``.

    - Drops the label's opening ``[`` and everything after it.
    - Returns the label text, without the ``[``.
    """
def commonmark_scan_angle_dest(body, i, n, budget=None):
    '''Find where a ``](<url>)`` link ends.

    - ``i`` is the index of the ``]``.
    - Returns the index of the closing ``>``, or ``None`` if not found.
    - Escaped characters such as ``\\>`` are skipped.
    - ``budget`` is optional (see ``commonmark_new_scan_budget()``).

    Example: in ``"[x](<https://a>)"``, ``i=2`` returns ``14``.
    '''
def commonmark_scan_paren_dest(text, i, n, budget=None):
    '''Find where a ``](url)`` link ends.

    - ``i`` is the index of the ``(``.
    - Returns the index of the matching ``)``, or ``None`` if the URL is
      not valid (for example, it contains a space or ``<``).
    - Balanced brackets inside the URL are allowed.
    - ``budget`` is optional (see ``commonmark_new_scan_budget()``).

    Example: in ``"[x](a_(b))"``, ``i=3`` returns ``9``.
    '''
def commonmark_scan_autolink_dest(text, i, n):
    '''Check whether ``<scheme:...>`` at ``i`` is an autolink.

    - ``i`` is the index of the ``<``.
    - Returns ``(end, still_valid)``:

      - ``end`` is the index of the closing ``>``, or ``None``.
      - ``still_valid`` is ``False`` once a space or other character that
        is not allowed is seen. It stays ``True`` if the text simply ends
        first.

    Examples:

    - ``"<https://a*b>"`` returns ``(12, True)``.
    - ``"<https://a b>"`` returns ``(None, False)``.
    '''

_PRIVATE_USE_RANGES: Incomplete
_PRIVATE_USE_TOTAL: Incomplete
_PRIVATE_USE_CLASS: Incomplete
_PRIVATE_USE_RE: Incomplete
_NON_PRIVATE_USE_RE: Incomplete

def _private_use_chars() -> Generator[Incomplete, Incomplete]:
    """Yield every Private Use character, in slot order."""
def commonmark_pick_emphasis_sentinel(body):
    '''Pick a marker character that does not appear anywhere in ``body``.

    - Converters temporarily swap ``*`` and ``_`` runs for numbered
      placeholders like ``S0S``, ``S1S`` (``S`` is the marker). Once they
      know which runs pair up, the placeholders are replaced with the
      service\'s bold or italic syntax.
    - The marker must not already be in the message, or user text could
      be mistaken for a placeholder.
    - It is taken from Unicode\'s Private Use area, which normal text
      almost never uses. Usually this is ``"\\ue000"``.
    - If the message already uses every Private Use character, a
      two-character marker is returned instead.

    Examples:

    - ``commonmark_pick_emphasis_sentinel("hi *there*")`` returns
      ``"\\ue000"``.
    - ``commonmark_pick_emphasis_sentinel("x\\ue000")`` returns
      ``"\\ue001"``.
    '''
def _commonmark_emphasis_marker_pattern(sentinel):
    """Match sentinel-wrapped indexes in the accompanying delimiter list."""
def commonmark_emphasis_run(body, i, n, delimiters, out, sentinel):
    '''Swap the ``*`` or ``_`` run at ``i`` for a numbered placeholder.

    - Adds a description of the run to ``delimiters`` (its character,
      length, and whether it can open or close emphasis).
    - Appends ``sentinel + index + sentinel`` to ``out``.
    - Returns the index just past the run.
    - Call ``commonmark_render_emphasis_markers()`` when done.

    Example: for ``"**bold**"`` at ``i=0`` with ``sentinel="S"``, ``out``
    gets ``"S0S"`` and ``2`` is returned.
    '''
def commonmark_render_emphasis_events(events, strong_markers, regular_markers):
    '''Build the markers to output for one ``*`` or ``_`` run.

    - ``events`` is the run\'s list of ``("open" | "close", is_strong)``.
    - Returns ``(close_part, open_part)``. Closing markers come first.

    Example: ``[("open", True)]`` with strong markers ``("<b>", "</b>")``
    returns ``("", "<b>")``.
    '''
def commonmark_render_emphasis_markers(text, delimiters, strong_markers, regular_markers, sentinel):
    '''Replace the placeholders with the service\'s bold and italic markers.

    - ``text`` and ``delimiters`` come from
      ``commonmark_emphasis_run()``.
    - ``strong_markers`` and ``regular_markers`` are ``(open, close)``
      pairs.
    - A run with no partner is put back as its original ``*`` or ``_``.

    Example: ``"**hi** and *x*"`` becomes ``"S0ShiS1S and S2SxS3S"``, and
    with ``("<b>", "</b>")`` and ``("<i>", "</i>")`` this returns
    ``"<b>hi</b> and <i>x</i>"``.
    '''
def _commonmark_escape_literal(text):
    """Escape syntax characters in fragments known to be literal text."""
def _scan_angle_terminator(text, start, n):
    """Find ``>)`` or report a trailing ``>`` split from the next chunk."""
def _cm_is_whitespace(ch):
    """Return whether ``ch`` is CommonMark whitespace or a boundary."""
def _cm_is_punctuation(ch):
    """Return whether ``ch`` is CommonMark punctuation or a symbol."""
def _cm_flanking(prev_ch, next_ch):
    """Return a delimiter run's left- and right-flanking flags."""
def commonmark_can_open_emphasis(delim_char, prev_ch, next_ch):
    '''Return whether a ``*`` or ``_`` run can start emphasis.

    - ``prev_ch`` and ``next_ch`` are the characters around the run
      (``None`` at the start or end of the text).
    - Follows the CommonMark rules: a run followed by a space cannot open.

    Example: ``commonmark_can_open_emphasis("*", " ", "x")`` is ``True``.
    '''
def commonmark_can_close_emphasis(delim_char, prev_ch, next_ch):
    '''Return whether a ``*`` or ``_`` run can end emphasis.

    - ``prev_ch`` and ``next_ch`` are the characters around the run
      (``None`` at the start or end of the text).
    - Follows the CommonMark rules: a run after a space cannot close.

    Example: ``commonmark_can_close_emphasis("*", "x", " ")`` is ``True``.
    '''
def commonmark_scan_delimiter_run(text, i, boundary_prev_ch=None, boundary_next_ch=None):
    '''Measure the ``*`` or ``_`` run at ``i``.

    - Returns ``(end, prev_ch, next_ch)``: the index after the run and
      the characters on either side (``None`` at an edge).
    - ``boundary_prev_ch`` and ``boundary_next_ch`` give the neighbours
      when ``text`` is only part of a longer message.

    Example: ``commonmark_scan_delimiter_run("**word", 0)`` returns
    ``(2, None, "w")``.
    '''
def commonmark_lookahead_closer_widths(next_chunk, boundary_prev_ch=None, boundary_next_ch=None):
    '''Find which emphasis runs could be closed by text that follows.

    - ``next_chunk`` is the start of the next piece of the message.
    - Returns ``{char: width}`` for each ``*`` or ``_`` closer found.
    - Markers inside code or links do not count.

    Examples:

    - ``commonmark_lookahead_closer_widths("tail** end")`` returns
      ``{"*": 2}``.
    - ``commonmark_lookahead_closer_widths("`**` x")`` returns ``{}``.
    '''
def commonmark_match_emphasis(delimiters):
    '''Pair up opening and closing ``*`` and ``_`` runs.

    - ``delimiters`` comes from ``commonmark_emphasis_run()``.
    - Follows the CommonMark pairing rules.
    - Adds ``("open" | "close", is_strong)`` entries to each run\'s
      ``"events"`` list. Returns the same list.

    Example: for ``"*text*"`` the first run gets ``[("open", False)]``
    and the second gets ``[("close", False)]``.
    '''
def commonmark_repair_chunk(text, pending, next_chunk=None, next_chunk_boundary_ch=None, record_atoms=None):
    '''Fix one piece of a split Markdown message so it displays correctly.

    - When a long message is split, bold or italic text can be cut in
      half. This closes it at the end of the piece.
    - ``pending`` tracks styles still open from earlier pieces. Start
      with ``{}`` and pass the returned state to the next call.
    - ``next_chunk`` is the text that comes next, used to check that a
      style really does close later.
    - Returns ``(fixed_text, pending)``.

    Example: ``commonmark_repair_chunk("**hello", {}, " world**")``
    returns ``("**hello**", {"**": 1})``.

    ``record_atoms`` (optional) is a list that collects
    ``(start, end, kind, payload)`` entries. Each ``kind`` is one of:

    - ``"plain"``: ordinary text, safe to cut anywhere.
    - ``"literal"``: one escape, code span, or link that must stay whole.
    - ``"delimiter"``: a ``*`` or ``_`` run.
    - ``"consumed"``: markup already closed by an earlier piece.
    - ``"resume"``: text plus the updated ``pending`` state.
    '''
def _commonmark_resolve_emphasis(out, delimiters, sentinel, text_len, last_char, pending, next_chunk, next_chunk_boundary_ch, closer_widths=None):
    """Resolve ``*`` and ``_`` runs and return ``(text, new_pending)``.

    ``text_len`` and ``last_char`` describe the requested prefix.
    ``closer_widths`` may supply precomputed closing-marker widths so the
    function does not need to scan ``next_chunk`` again.
    """
def _cm_build_range_max_table(values):
    """Precompute range maximums for quick repeated lookups.

    Each row covers larger power-of-two windows. ``_cm_range_max()`` combines
    two of those windows to find the largest value in any requested range.
    """
def _cm_range_max(table, lo, hi):
    """Return ``max(values[lo:hi])`` using a table built by
    ``_cm_build_range_max_table()``. Requires ``hi > lo``.
    """

class _CmCloserRunIndex:
    """Find the widest closing-marker run in a requested text range.

    ``commonmark_scan_closer_runs()`` builds one index for ``*`` and one for
    ``_`` so repeated prefix checks do not scan the same text again.
    """
    __slots__: Incomplete
    _starts: Incomplete
    _ends: Incomplete
    _table: Incomplete
    def __init__(self, starts, ends, widths) -> None: ...
    def widest_in_window(self, window_start, window_end):
        """Return the widest closing run visible in this range, up to 3.

        Partly visible runs are shortened to the visible width. Call
        ``straddles()`` first and use a direct scan when a boundary cuts a run.
        """
    def straddles(self, position):
        """Return whether ``position`` falls inside a recorded marker run.

        A boundary inside a run changes which neighboring characters are
        visible, so callers must directly rescan that range for a safe result.
        """

def commonmark_scan_closer_runs(text, boundary_next_ch=None):
    '''Index the ``*`` and ``_`` runs in ``text`` that could close emphasis.

    - Built once so the same text can be checked many times quickly.
    - Stops at the first escape, code span, or link, because those can
      change the meaning of text after them.
    - Returns ``(index_by_char, covered_end)``:

      - ``index_by_char`` has one index for ``*`` and one for ``_``.
      - ``covered_end`` is how far into ``text`` the index can be used.

    Example: ``commonmark_scan_closer_runs("a** b_ `c*`")`` gives a
    ``covered_end`` of ``7``, where the code span starts.
    '''
def commonmark_scan_repair_region(text, pending, lookahead_span):
    '''Scan text once so many shorter cuts of it can be repaired quickly.

    - Used when searching for the longest piece that fits a length limit.
    - Pass the results to ``commonmark_materialize_repair()``, with the
      same ``pending`` and ``lookahead_span``.
    - Returns ``(recorded_sections, covered_end, sentinel)``:

      - ``recorded_sections``: ``(start, end, kind, payload)`` entries
        (see ``commonmark_repair_chunk()``).
      - ``covered_end``: how far the sections can be reused.
      - ``sentinel``: the marker from
        ``commonmark_pick_emphasis_sentinel()``.

    Example: ``"**hello world**"`` records a ``"delimiter"``, a
    ``"plain"`` section ``"hello world"``, and another ``"delimiter"``.
    '''
def commonmark_materialize_repair(body, offset, cut, pending, scan_atoms, covered_end, sentinel, lookahead_span, closer_index=None, closer_covered_end=None):
    '''Repair the first ``cut`` characters of ``body`` from ``offset``,
    reusing a scan from ``commonmark_scan_repair_region()``.

    - Gives the same result as ``commonmark_repair_chunk()`` with
      ``next_chunk`` set to the next ``lookahead_span`` characters.
    - Pass the values from ``commonmark_scan_repair_region()`` with the
      same ``pending`` state.
    - ``closer_index`` and ``closer_covered_end`` (from
      ``commonmark_scan_closer_runs()``) are optional but save a rescan.

    Example: after scanning ``"**hello world**"``, a ``cut`` of ``7``
    returns ``("**hello**", {"**": 1})``.
    '''
def _section_text_end(text: str, start: int, tail: int) -> int:
    """Return the end of intro or section text starting near ``start``.

    Text ends at trailing whitespace or before the next heading line.
    """
def commonmark_sections(markdown: str, name_maxlen: int, value_maxlen: int) -> tuple[str, list[tuple[str, str]]]:
    '''Split Markdown into intro text and ``(heading, text)`` sections.

    - Used for services that show messages as titled fields.
    - Headings are cut to ``name_maxlen``.
    - Section text longer than ``value_maxlen`` continues in extra
      sections with the same heading.
    - A heading with no text under it gets ``""``.

    Example: ``"Intro\\n# A\\nsome text\\n# B"`` returns
    ``("Intro", [("A", "some text"), ("B", "")])``.
    '''
