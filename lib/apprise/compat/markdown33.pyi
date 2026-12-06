from _typeshed import Incomplete
from markdown import Markdown as Markdown
from markdown.postprocessors import Postprocessor

_ESCAPED_PLACEHOLDER_RE: Incomplete

class _UnescapePostprocessor(Postprocessor):
    """Restore backslash-escaped characters as valid HTML."""
    def run(self, text: str) -> str:
        """Replace each escape placeholder with its HTML-safe character."""

def escape_placeholders_as_html(md: Markdown) -> None:
    """Make ``md`` write backslash-escaped characters as valid HTML."""
