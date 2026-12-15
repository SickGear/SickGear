from _typeshed import Incomplete
from typing import Any, Callable, TypeVar

_T = TypeVar('_T')
_HAS_SLOTS: Incomplete

def dataclass_compat(*dargs: Any, **dkwargs: Any) -> Callable[[_T], _T]:
    """dataclass() wrapper that drops ``slots=`` on Python 3.9."""
