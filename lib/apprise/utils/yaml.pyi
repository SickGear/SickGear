from .template import TEMPLATE_VAR_RE as TEMPLATE_VAR_RE, TemplatePlaceholderMap as TemplatePlaceholderMap, normalize_name as normalize_name
from _typeshed import Incomplete
from collections.abc import Collection
from typing import Any

YAML_REAPPLY_SKIP: Incomplete
YAML_EXPANDED_MAX: int
YAML_DEPTH_MAX: int

def expanded_size(value: Any) -> tuple[int, int] | None:
    """Return ``(values, depth)`` after aliases expand, or None for a loop.

    Each container is measured once, and iterative traversal safely handles
    shared or deeply nested structures.
    """
def template_references(value: Any) -> set[str]:
    """Return normalized ``${NAME}`` references from YAML URL values.

    URL mapping keys are inspected because Apprise permits a URL to introduce
    settings below it. Other mapping keys are literal YAML/plugin setting names
    and must never become variables; only their values are searched.

    Traversal is iterative and visits aliased containers once. This handles
    YAML anchors and cycles without recursion growth while the bounded template
    expression keeps each string scan linear.
    """
def template_in_schema(url: Any, declared: Collection[str]) -> str | None:
    """Return a declared variable used before a URL's ``://`` separator.

    The schema chooses the temporary parser before template values are known,
    so it can never be variable. Marker-like text that was not declared remains
    ordinary text and follows Apprise's normal invalid-URL handling.
    """
def dropped_template(url: str, results: dict, placeholders: TemplatePlaceholderMap | None) -> str | None:
    """Return a declared marker discarded by a service URL parser.

    Some URL positions are type-sensitive. A parser may appear to accept a
    placeholder while dropping it or damaging a nearby field. Rejecting that
    entry is safer than later constructing a service from incomplete values.
    """
def templated_tag(results: Any, placeholders: TemplatePlaceholderMap | None) -> bool:
    """Return whether a parsed entry makes ``tag`` or ``tags`` variable.

    Tags control Apprise routing and therefore must be known before a pending
    notification service is resolved. A tag or tags value on the URL itself
    belongs to the plugin and is not checked.
    """
