"""Batch TLS records on a socket owned by the caller.

The first read uses the socket's timeout. After a full record, recv_tls()
can read more without waiting, then restores the timeout. The next read
reports any EOF or error found during read-ahead.
"""

from __future__ import annotations

import typing

from ..anytls import stdlib_ssl as ssl

if typing.TYPE_CHECKING:
    import ssl as _ssl

__all__ = (
    "RECV_MAX",
    "TLS_SOCKET_TYPE",
    "met_ahead",
    "recv_tls",
)

#: A TLS record never carries more plaintext than this.
_RECORD_MAX: int = 16384
#: Largest amount a single call returns, however much was asked for.
RECV_MAX: int = 262144
#: The only type :func:`recv_tls` is meant for. Compare with ``sock.__class__``:
#: subclasses and other TLS backends may not behave as assumed here.
TLS_SOCKET_TYPE: type | None = ssl.SSLSocket if ssl is not None else None
#: Where an error met while reading ahead waits for the next call.
_DEFERRED_ERROR = "_urllib3_deferred_recv_error"
#: Set once reading ahead met the end of the stream, or an error.
_MET_AHEAD = "_urllib3_recv_met_ahead"


def met_ahead(sock: typing.Any) -> bool:
    """Whether reading ahead on ``sock`` met the end of the stream, or an error.

    If so the kernel has nothing left to make that socket look readable, yet
    the next read returns at once to report it. Whoever waits for a socket to
    be readable before reading it has to ask this first.

    Any kind of socket may be given, only those :func:`recv_tls` read can
    answer true.
    """
    state = getattr(sock, "__dict__", None)

    return state is not None and _MET_AHEAD in state


def recv_tls(sock: _ssl.SSLSocket, bufsize: int) -> bytes:
    """``sock.recv(bufsize)``, possibly spanning several TLS records.

    The caller must be the only user of ``sock`` for the duration of the call,
    for I/O as well as for its timeout.

    An error met after some bytes were obtained is raised by the next call, so
    that those bytes are delivered first, as successive ``recv()`` would have.
    """
    state = sock.__dict__
    error = state.get(_DEFERRED_ERROR)

    if error is not None:
        del state[_DEFERRED_ERROR]
        state.pop(_MET_AHEAD, None)
        raise error

    data = sock.recv(bufsize)

    # anything but a full record means the peer is not pouring data.
    if len(data) != _RECORD_MAX or bufsize < 2 * _RECORD_MAX:
        return data

    timeout = sock.gettimeout()

    if timeout == 0:
        return data

    parts = [data]
    room = (bufsize if bufsize < RECV_MAX else RECV_MAX) - _RECORD_MAX

    try:
        sock.settimeout(0)

        while room >= _RECORD_MAX:
            data = sock.recv(_RECORD_MAX)

            if not data:
                # the peer is done. Every read reports it from now on, but
                # nothing in the kernel says so any more.
                state[_MET_AHEAD] = True
                break

            parts.append(data)
            room -= len(data)
    except (ssl.SSLWantReadError, ssl.SSLWantWriteError):
        pass  # nothing more for now, OpenSSL keeps what it has.
    except OSError as e:
        state[_DEFERRED_ERROR] = e
        state[_MET_AHEAD] = True
    finally:
        try:
            sock.settimeout(timeout)
        except OSError:
            pass  # closed meanwhile, there is nothing left to restore.

    return b"".join(parts)
