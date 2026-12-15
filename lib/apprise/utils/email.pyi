from ..attachment.file import AttachFile as AttachFile
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..logger import logger as logger
from _typeshed import Incomplete
from email.message import Message

EMAIL_HEADER_MAXLEN: int
EMAIL_FILENAME_MAXLEN: int
EMAIL_NESTING_MAX: int
EMAIL_PARTS_MAX: int
EMAIL_ATTACH_MAX: int
EMAIL_FILENAME_STRIP_RE: Incomplete

def email_uncomment(value: object) -> str:
    '''Return a header with its comments taken out.

    - Comments are in brackets, and may hold nested or escaped brackets
      (https://www.rfc-editor.org/rfc/rfc5322#section-3.2.2).
    - Text in quotes is kept as written, so a file name such as
      "report (1).pdf" keeps its brackets.
    - The header is read once, one character at a time.
    '''

class EmailPart(Message):
    """One part of an email, which knows where it sits in the email."""
    depth: int
    total: Incomplete
    uncommented: Incomplete
    def __init__(self, *args, **kwargs) -> None: ...
    def attach(self, payload: EmailPart) -> None:
        """Add a part inside this one, refusing an email too deep or too big.

        The parser adds each part before reading what is inside it, so such
        an email is refused before the slow reading starts.
        """
    def get(self, name: str, failobj: object | None = None) -> object:
        '''Return a header, without comments in the ones that shape a part.

        - Python reads the content type, disposition and transfer encoding
          (and their settings, such as the charset or boundary) as if they
          had no comments, so "charset=iso-8859-1 (Latin)" would otherwise
          fail to decode.
        - The content type is given without spaces around its "/", which
          Python would otherwise read as part of the type.
        - The transfer encoding is given as its one word in lower case, the
          way Python compares it when it decodes a part.
        - Every header is kept as written, so a forwarded email is written
          out unchanged.
        '''
    def get_content_maintype(self) -> str:
        '''Return the main content type, such as "text" or "message".

        A forwarded email encoded for sending, as message/global may be
        (https://www.rfc-editor.org/rfc/rfc6532#section-3.7), counts as
        plain data.  The parser then keeps it as it was sent (instead of
        reading the encoded text as an email), so it is decoded like any
        other file.
        '''

def email_text(value: object | None, spaces: bool = False, maxlen: int = ...) -> str | None:
    """Return a header (or file name) decoded to text, or ``None``.

    - The text is always kept on one line.
    - Runs of spaces become one space, unless ``spaces`` is set (a file
      name keeps the spaces it was given).
    - A value longer than ``maxlen`` counts as missing.
    """
def email_filename(part: Message) -> str | None:
    """Return the file name a part gives, as the sender wrote it.

    - ``None`` means the part names no file.
    - An empty string means it names one that can not be read.
    - Raw 8-bit text (such as UTF-8) keeps its characters.
    - The name is not decoded or cleaned up yet (see email_safe_name()).
    """
def email_safe_name(value: str) -> str:
    """Return a file name decoded and made safe to show.

    - An empty string means nothing usable is left (the file then gets a
      plain name).
    - A name longer than EMAIL_FILENAME_MAXLEN is not decoded at all.
    - Only the last part of a path is kept, as mail programs do
      (https://www.rfc-editor.org/rfc/rfc2183#section-2.3).
    - Control characters and text direction marks are taken out.
    """
def email_to_notification(raw: bytes, attach_max: int = ...) -> tuple[str, str, list[tuple[str | None, str, bytes]]]:
    """Return the title, body and files of an RFC 5322 email message.

    - The Subject becomes the title.
    - The body names the sender and the date, followed by the message text
      (plain text first, otherwise HTML, otherwise any other kind of text).
    - Every other part a mail program shows as a file (an attachment, an
      image or a forwarded email) is returned as a (name, content type,
      content) entry, up to ``attach_max`` of them (0 returns none).

    An email nested more than EMAIL_NESTING_MAX levels deep, or with more
    than EMAIL_PARTS_MAX parts, raises ValueError.
    """
def email_attachments(folder: str, files: list[tuple[str | None, str, bytes]]) -> list[AttachFile]:
    '''Save the files of an email into ``folder`` and return them.

    - ``files`` holds (name, content type, content) entries.
    - Each file is saved under a number, so its name (which the sender
      chose) can never point anywhere else on disk.
    - A file without a name is named after its type, such as
      "attachment-1.pdf".
    '''
