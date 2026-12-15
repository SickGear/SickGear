import contextlib
from .logger import logger as logger
from _typeshed import Incomplete
from collections.abc import Callable as Callable, Iterator

GETTEXT_LOADED: bool
ACTIVE_GETTEXT: Incomplete

class AppriseLocale:
    """Load and switch between gettext languages as needed."""
    _domain: str
    _locale_dir: Incomplete
    _local_re: Incomplete
    _env_variables: Incomplete
    _locale_variables: Incomplete
    _default_encoding: str
    _fn: str
    _default_language: str
    _gtobjs: Incomplete
    lang: Incomplete
    __fn_map: Incomplete
    def __init__(self, language: str | None = None) -> None:
        """Use the requested language or detect it from the operating system.

        The configured default language is used when detection fails.
        """
    def add(self, lang: str | None = None, set_default: bool = True) -> bool:
        """Add a language to our list."""
    @contextlib.contextmanager
    def lang_at(self, lang: str | None, mapto: str = ...) -> Iterator[Callable[[str], str] | None]:
        """Temporarily use a language and yield its translation function.

        For example::

            with at.lang_at('fr'):
                # Strings use French within this block.
        """
    @property
    def gettext(self) -> Callable[[str], str]:
        """Return the current language gettext() function.

        Useful for assigning to `_`
        """
    @staticmethod
    def normalize_language(lang: str | None) -> str | None:
        """Normalize a language code, or return None when it is invalid.

        Matching is case insensitive. A hyphen or an underscore separates a
        region, so ``en-CA``, ``en_CA``, and ``EN-ca`` all become ``en_CA``.
        A codeset or modifier is dropped, so ``en_CA.UTF-8@euro`` becomes
        ``en_CA``. Only the first value of a preference list is used.
        """
    @staticmethod
    def is_ansii_locale(value: str | None) -> bool:
        """Return True when ``value`` names the C (or POSIX) locale."""
    @staticmethod
    def language_candidates(lang: str | None) -> list[str]:
        """Return matching catalogs in preference order.

        For example, ``en_CA`` searches ``en_CA`` and then ``en``. Invalid
        values return an empty list.
        """
    @staticmethod
    def detect_language(lang: str | None = None, detect_fallback: bool = True) -> str | None:
        """Return a normalized language from the input or the system."""
    def __getstate__(self) -> dict:
        """Return state that can be pickled."""
    def __setstate__(self, state: dict) -> None:
        """Restore pickled state and reload its language."""

LOCALE: Incomplete

class LazyTranslation:
    """Translate text only when it is converted to a string."""
    text: Incomplete
    def __init__(self, text: str, *args, **kwargs) -> None:
        """Store our text."""
    def __str__(self) -> str: ...

def gettext_lazy(text: str) -> LazyTranslation:
    """Return text that is translated when converted to a string."""
Translatable = str | LazyTranslation
