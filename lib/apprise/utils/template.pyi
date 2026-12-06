import re
from ..exception import AppriseTemplateError as AppriseTemplateError
from _typeshed import Incomplete
from typing import Any

TEMPLATE_ENV_PREFIX: str
TEMPLATE_NAME_MAXLEN: int
MAX_TEMPLATE_VALUE_LEN: int
MAX_RESOLVED_URL_LEN: int
TEMPLATE_NAME_PATTERN: Incomplete
TEMPLATE_VAR_RE: Incomplete
TEMPLATE_NAME_RE: Incomplete
INVALID_VALUE_RE: Incomplete
PLACEHOLDER_VAR: str
PLACEHOLDER_ATTEMPTS: int

def normalize_name(name: str) -> str:
    """Return the form of a variable name used for lookups.

    Names are matched without regard to case, so TARGET, Target and
    target all refer to the same variable.
    """
def validate_value(name: str, value: Any) -> str:
    """Check a supplied value and return it as a string.

    Accepts strings and plain numbers or booleans, which are converted
    to text.  Anything else, along with an over-long value or one
    holding control characters, is rejected.
    """
def validate_overrides(overrides: Any) -> dict:
    """Check the values handed in for one call and return them.

    A mapping of name/value pairs is the only accepted form.  Anything
    else, along with a name that does not look like a variable name, is
    turned down here so it can never reach a log entry or a URL.
    """

class TemplateVariable:
    """One variable declared in a ``template:`` section."""
    __slots__: Incomplete
    name: Incomplete
    default: Incomplete
    def __init__(self, name: str, default: str | None = None) -> None:
        """Store the normalized name and its optional fallback value."""
    @property
    def required(self) -> bool:
        """Report whether the configuration gave this name no default."""
    def __repr__(self) -> str:
        """Show the variable name and whether a value is required."""

class TemplateSchema:
    """Every variable a configuration declares."""
    __slots__: Incomplete
    variables: Incomplete
    def __init__(self, variables: dict | None = None) -> None:
        """Create a schema from an optional normalized variable mapping."""
    @staticmethod
    def parse(entries: Any) -> TemplateSchema:
        """Read a ``template:`` section into a schema.

        Two layouts are accepted and mean the same thing:

        - a list of ``- name`` or ``- name: default`` entries
        - a mapping of ``name: default`` entries

        In both cases a name without a default needs a value from the call
        or the environment before its URL can load.
        """
    @property
    def names(self) -> tuple:
        """Return all declared names in their stored order."""
    @property
    def required(self) -> tuple:
        """Return names that have no default value."""
    def __contains__(self, name: str) -> bool:
        """Match a declared name without regard to case."""
    def __bool__(self) -> bool:
        """Report whether the schema declares at least one variable."""

class TemplatePlaceholderMap:
    """Swap declared variables for parse-safe placeholders and back.

    Each placeholder uses characters accepted throughout a URL. This lets the
    URL parse normally before the real value is known, then restores or fills
    the variable afterward.
    """
    schema: Incomplete
    placeholders: Incomplete
    _vars: Incomplete
    nonce: Incomplete
    def __init__(self, schema: TemplateSchema, content: str = '') -> None:
        """Create a placeholder map that avoids text already in the file."""
    def _placeholder(self, name: str) -> str:
        """Return one reusable placeholder for a variable name."""
    def encode(self, text: Any) -> Any:
        """Replace declared variables.

        Undeclared markers remain unchanged.
        """
    def encode_url(self, url: Any) -> Any:
        """Replace declared variables after a URL's ``://`` separator.

        The schema stays literal so a supplied value cannot select the
        service.
        """
    def encode_obj(self, obj: Any, memo: dict | None = None) -> Any:
        """Replace variables in YAML values without changing setting names."""
    def _walk(self, obj: Any, fn, memo: dict | None = None, names: bool = False) -> Any:
        """Rebuild a nested value, running ``fn`` over each string.

        ``names`` also transforms mapping names. Parsed URL fields enable it
        for query names, while YAML setting names remain literal.
        """
    _pattern: Incomplete
    @property
    def pattern(self) -> re.Pattern:
        """A regex matching any placeholder this map handed out."""
    def used(self, obj: Any) -> set:
        """Return the variable names a parsed entry still needs."""
    def display(self, text: Any) -> Any:
        """Put ``${NAME}`` back in place of a placeholder."""
    def substitute(self, obj: Any, values: dict) -> Any:
        """Drop the real values in where the placeholders sit."""

def resolve_values(schema: TemplateSchema, overrides: dict | None = None, environ: dict | None = None, names: set | None = None) -> dict:
    """Resolve requested variables by precedence.

    Each variable is looked for in this order:

    - a value handed in directly for this call
    - the default written in the configuration
    - the ``APPRISE_TEMPLATE_<NAME>`` environment variable

    Call and environment values are trimmed. Blank ones read as unsupplied,
    so the next source is used. Configuration defaults stay as written.

    Use ``names`` to resolve only one entry's variables. ``environ`` replaces
    the process environment and should contain text values; ``{}`` disables
    those lookups. Missing required values raise an error.
    """
