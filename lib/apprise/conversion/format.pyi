from ..common import NotifyFormat as NotifyFormat
from ..logger import logger as logger
from ..url import URLBase as URLBase
from .html import HTMLConverter as HTMLConverter, HTMLMarkdownConverter as HTMLMarkdownConverter
from _typeshed import Incomplete
from collections.abc import Sequence

_COMMONMARK_ESCAPABLE_RE: Incomplete

def convert_between(from_format, to_format, content):
    """Convert content between supported Apprise formats.

    The original content is returned when no converter exists for the pair.
    """

_MARKDOWN_EXTENSIONS: Incomplete

def markdown_to_html(content: str, extensions: Sequence[str] | None = None) -> str:
    """Convert Markdown content to HTML.

    ``extensions`` replaces the default Python-Markdown extensions.
    """
def text_to_html(content):
    """Convert plain text content to HTML."""
def text_to_markdown(content):
    """Converts specified content from plain text to CommonMark.

    Escapes CommonMark-significant characters, including backslashes, so
    plain text renders literally in Markdown destinations.
    """
def html_to_text(content):
    """Convert HTML content to plain text."""
def html_to_markdown(content):
    """Convert HTML content to CommonMark."""

CONVERTERS: Incomplete
