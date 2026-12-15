"""Buffered reads for asyncio connections.

Transports can write directly into the reader's buffer. The same reader
handles pending reads across a TLS upgrade.
"""

from __future__ import annotations

import asyncio
import socket
import typing

__all__ = (
    "AsyncBufferedReader",
    "open_connection",
)

#: A connection that only ever sees small responses never needs more than this.
_INITIAL_SIZE: int = 16384
#: Upper bound we grow to on our own. Reached after a few full buffers in a row.
_MAX_SIZE: int = 262144
#: What an idle reader holds: nothing.
_NO_STORE = memoryview(b"")


class AsyncBufferedReader(asyncio.StreamReader, asyncio.BufferedProtocol):
    """A ``StreamReader`` the transport fills in place.

    Everything that is not incoming data (EOF, loss of connection, write flow
    control) is forwarded to the ``StreamReaderProtocol`` given to
    :meth:`attach`, so the associated ``StreamWriter`` works as usual.

    ``readline()`` and ``readuntil()`` are not supported.
    """

    _protocol: asyncio.StreamReaderProtocol
    # maintained by asyncio.StreamReader, declared for the type checker.
    _transport: typing.Any
    _paused: bool
    _eof: bool
    _exception: BaseException | None

    def __init__(self, loop: asyncio.AbstractEventLoop) -> None:
        # memory is taken when the transport has something for us, and given
        # back once a light exchange is over: an idle connection holds none.
        self._view = _NO_STORE
        self._capacity = 0
        # unread bytes are view[_start:_end], free space is view[_end:].
        self._start = 0
        self._end = 0
        # a buffer was filled to the brim: the next one should be larger.
        self._grow = False

        super().__init__(limit=_MAX_SIZE, loop=loop)

    @property
    def _buffer(self) -> memoryview:
        """What ``StreamReader`` and its users look at to know whether data is ready."""
        return self._view[self._start : self._end]

    @_buffer.setter
    def _buffer(self, value: typing.Any) -> None:
        pass  # StreamReader.__init__ installs a bytearray we have no use for.

    def attach(self, protocol: asyncio.StreamReaderProtocol) -> None:
        """Name the protocol that handles everything but incoming data."""
        self._protocol = protocol

    def rebind(self, transport: asyncio.BaseTransport) -> None:
        """Another transport now feeds us (TLS upgrade), flow control moves to it."""
        if self._paused:
            # what we stopped has to be restarted by us, nobody else will.
            self._paused = False
            self._transport.resume_reading()

        self._transport = transport

        if self._end >= _MAX_SIZE:
            self._pause()

    def _pause(self) -> None:
        """Enough is waiting for the consumer, stop the producer."""
        if self._paused or self._transport is None:
            return

        try:
            self._transport.pause_reading()
        except NotImplementedError:
            # the transport can't be paused, get_buffer() will make room.
            self._transport = None
        else:
            self._paused = True

    def _resize(self, capacity: int) -> None:
        """Move to a store of another size, carrying over the unread bytes."""
        view = memoryview(bytearray(capacity))
        unread = self._end - self._start

        if unread:
            view[:unread] = self._view[self._start : self._end]

        self._view = view
        self._capacity = capacity
        self._start = 0
        self._end = unread

    def _take(self, n: int) -> bytes:
        """Hand out up to ``n`` unread bytes. The only copy we ever make."""
        start = self._start
        end = self._end

        if n < end - start:
            end = start + n
            self._start = end
            return self._view[start:end].tobytes()

        data = self._view[start:end].tobytes()

        self._start = self._end = 0

        if self._grow:
            self._grow = False
            self._resize(self._capacity * 2)
        elif end <= _INITIAL_SIZE:
            # a light exchange, or the tail of a heavy one.
            self._view = _NO_STORE
            self._capacity = 0

        if self._paused:
            self._paused = False
            self._transport.resume_reading()

        return data

    # asyncio.BufferedProtocol

    def connection_made(self, transport: asyncio.BaseTransport) -> None:
        self._protocol.connection_made(transport)

    def get_buffer(self, sizehint: int) -> memoryview:
        if self._end == self._capacity:
            # we normally pause the transport before this can happen, but
            # some implementations push everything they have regardless.
            if self._start:
                unread = self._end - self._start
                self._view[:unread] = self._view[self._start : self._end]
                self._start = 0
                self._end = unread
            else:
                self._grow = False
                self._resize(self._capacity * 2 or _INITIAL_SIZE)

        return self._view[self._end :]

    def buffer_updated(self, nbytes: int) -> None:
        self._end += nbytes
        self._wakeup_waiter()  # type: ignore[attr-defined]

        if self._end >= _MAX_SIZE:
            self._pause()
        elif self._end == self._capacity:
            self._grow = True

    def eof_received(self) -> bool | None:
        return self._protocol.eof_received()

    def connection_lost(self, exc: Exception | None) -> None:
        self._protocol.connection_lost(exc)

    def pause_writing(self) -> None:
        self._protocol.pause_writing()

    def resume_writing(self) -> None:
        self._protocol.resume_writing()

    # asyncio.StreamReader

    def feed_data(self, data: bytes) -> None:  # type: ignore[override]
        offset = 0
        total = len(data)

        while offset < total:
            buf = self.get_buffer(total - offset)
            count = min(len(buf), total - offset)
            buf[:count] = data[offset : offset + count]
            self.buffer_updated(count)
            offset += count

    async def read(self, n: int = -1) -> bytes:
        if self._exception is not None:
            raise self._exception

        if n == 0:
            return b""

        if n < 0:
            # until EOF. the size asked for has to be positive whatever we
            # currently hold: read(0) returns at once, which is not EOF.
            blocks: list[bytes] = []
            while True:
                block = await self.read(_MAX_SIZE)
                if not block:
                    break
                blocks.append(block)
            return b"".join(blocks)

        if self._start == self._end and not self._eof:
            await self._wait_for_data("read")  # type: ignore[attr-defined]

        return self._take(n)

    async def readexactly(self, n: int) -> bytes:
        if n < 0:
            raise ValueError("readexactly size can not be less than zero")

        if self._exception is not None:
            raise self._exception

        if n == 0:
            return b""

        # nothing is consumed until everything is there: a cancelled call
        # leaves the stream as it found it.
        while self._end - self._start < n:
            if self._eof:
                raise asyncio.IncompleteReadError(self._take(n), n)

            if self._capacity < n:
                self._resize(n if n > _INITIAL_SIZE else _INITIAL_SIZE)

            await self._wait_for_data("readexactly")  # type: ignore[attr-defined]

        return self._take(n)

    async def readline(self) -> bytes:
        raise NotImplementedError("AsyncBufferedReader does not support readline()")

    async def readuntil(self, separator: typing.Any = b"\n") -> bytes:
        raise NotImplementedError("AsyncBufferedReader does not support readuntil()")


async def open_connection(
    sock: socket.socket,
) -> tuple[AsyncBufferedReader, asyncio.StreamWriter]:
    """Like ``asyncio.open_connection(sock=sock)`` with an :class:`AsyncBufferedReader`."""
    loop = asyncio.get_running_loop()

    reader = AsyncBufferedReader(loop)
    protocol = asyncio.StreamReaderProtocol(reader, loop=loop)
    reader.attach(protocol)

    transport, _ = await loop.create_connection(lambda: reader, sock=sock)

    return reader, asyncio.StreamWriter(transport, protocol, reader, loop)
