from _typeshed import Incomplete
from typing import Any

class _Element:
    """One element that has been opened but not yet closed."""
    __slots__: Incomplete
    tag: Incomplete
    text: list[str]
    leaf: bool
    def __init__(self, tag: str) -> None: ...

def flatten_xml_response(xml_response: str | None, keep_map: dict[str, str], defaults: dict[str, Any] | None = None) -> dict[str, Any]:
    '''Turns a small, flat XML response (like the ones AWS SES/SNS send
    back) into a plain dictionary.

    - `keep_map` maps an XML tag name to the dictionary key its text
      should be stored under, e.g. {"RequestId": "request_id"}.
    - `defaults` seeds the returned dictionary (and is never mutated),
      so callers can guarantee certain keys always exist even when the
      response never mentions them. `type` is always set to the name
      of the root tag.
    - Tags are read exactly as the document spells them, so a default
      XML namespace on the root does not have to be repeated on every
      tag name we look for.
    - A document carrying a DTD is refused outright. A handful of
      nested entity definitions can otherwise expand into megabytes of
      text before the parser gives up, and AWS never sends one.
    - Walks the document as it is read instead of building a tree, so
      an unusually deep response can\'t blow up with a RecursionError.
    - A tag with no text at all (e.g. `<Message/>`) is treated as an
      empty string rather than raising.

    Bad input (not a string, not parseable XML) just yields the
    defaults back with `type` left as None.
    '''
