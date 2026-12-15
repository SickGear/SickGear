"""Nonblocking batched UDP reads on Linux."""

from __future__ import annotations

import ctypes
import errno
import mmap
import os
import socket
import struct

_BATCH = 32
_MAX_PAYLOAD = 2 * 1024 * 1024
_DONTWAIT = int(socket.MSG_DONTWAIT)
_CMSG = struct.Struct("@Nii")


class _IOVec(ctypes.Structure):
    _fields_ = [("base", ctypes.c_void_p), ("length", ctypes.c_size_t)]


class _MsgHdr(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_void_p),
        ("namelen", ctypes.c_uint),
        ("iov", ctypes.c_void_p),
        ("iovlen", ctypes.c_size_t),
        ("control", ctypes.c_void_p),
        ("controllen", ctypes.c_size_t),
        ("flags", ctypes.c_int),
    ]


class _MMsgHdr(ctypes.Structure):
    _anonymous_ = ("msg_hdr",)
    _fields_ = [("msg_hdr", _MsgHdr), ("length", ctypes.c_uint)]


if _CMSG.size != socket.CMSG_LEN(0):
    raise ImportError("Unsupported Linux control message header")

# Sparse writes must not fault in a huge page for each handful of datagrams.
_NO_HUGEPAGE: int = getattr(mmap, "MADV_NOHUGEPAGE")
_DONTNEED: int = getattr(mmap, "MADV_DONTNEED")
_madvise = mmap.mmap.madvise

_recvmmsg = ctypes.CDLL(None, use_errno=True).recvmmsg
_recvmmsg.argtypes = [
    ctypes.c_int,
    ctypes.POINTER(_MMsgHdr),
    ctypes.c_uint,
    ctypes.c_int,
    ctypes.c_void_p,
]
_recvmmsg.restype = ctypes.c_int


class DatagramBatch:
    def __init__(self, size: int) -> None:
        from ._gro import _SYNC_ANCBUFSIZE, _unpack_gro

        self.unpack_gro = _unpack_gro
        self.size = size
        self.width = min(_BATCH, _MAX_PAYLOAD // size)
        self.reusable = True
        self.touched = 0  # End of the last slot that held more than a page.
        ancsize = _SYNC_ANCBUFSIZE
        self.control = (ctypes.c_char * ancsize * self.width)()
        self.iov = (_IOVec * self.width)()
        self.headers = (_MMsgHdr * self.width)()
        self.slots = list(self.headers)
        self.payload = mmap.mmap(-1, size * self.width, flags=mmap.MAP_PRIVATE)
        try:
            _madvise(self.payload, _NO_HUGEPAGE)
            base = ctypes.addressof(ctypes.c_char.from_buffer(self.payload))
            for i, header in enumerate(self.slots):
                self.iov[i] = _IOVec(base + i * size, size)
                header.iov = ctypes.addressof(self.iov[i])
                header.iovlen = 1
                header.control = ctypes.addressof(self.control[i])
                header.controllen = ancsize
            self.template = bytes(self.headers)
        except (OSError, MemoryError):
            self.payload.close()
            raise

    def close(self) -> None:
        self.payload.close()

    def recv_into(self, sock: socket.socket, packets: list[bytes], gro: bool) -> bool:
        # Keep the open file description alive across the GIL-releasing call.
        # close()/detach() can invalidate the original socket on another thread.
        fd = sock.fileno()
        try:
            owned_fd = os.dup(fd)
        except OSError:
            return False  # The ordinary receive uses the original descriptor.
        try:
            if sock.fileno() != fd:
                raise OSError(errno.EBADF, os.strerror(errno.EBADF))
            # The iovecs point into this mapping while libc is reading.
            with memoryview(self.payload):
                while len(packets) <= _BATCH:
                    # The kernel overwrites msg_controllen and msg_flags.
                    ctypes.memmove(self.headers, self.template, len(self.template))
                    width = min(self.width, _BATCH + 1 - len(packets))
                    count = _recvmmsg(owned_fd, self.headers, width, _DONTWAIT, None)
                    if count < 0:
                        code = ctypes.get_errno()
                        if code in (errno.EAGAIN, errno.EMSGSIZE, errno.EINTR):
                            break
                        if _syscall_unavailable(code):
                            raise NotImplementedError("recvmmsg is unavailable")
                        raise OSError(code, os.strerror(code))
                    self._unpack(packets, count, gro)
                    if count < width:
                        break
            return True
        finally:
            os.close(owned_fd)
            self._release()

    def _release(self) -> None:
        # Return large reads to the kernel. The mapping and headers stay usable.
        end = self.touched
        if end:
            self.touched = 0
            try:
                _madvise(self.payload, _DONTNEED, 0, min(end, len(self.payload)))
            except (OSError, ValueError):
                self.reusable = False

    def _unpack(self, packets: list[bytes], count: int, gro: bool) -> None:
        for i in range(count):
            header = self.slots[i]
            offset = i * self.size
            length = header.length
            if length > self.size:
                raise OSError(errno.EIO, "recvmmsg returned an invalid datagram length")
            # Keep at most two touched pages per slot between reads (unaligned slots).
            if length > mmap.PAGESIZE:
                self.touched = max(self.touched, offset + length)
            data = self.payload[offset : offset + length]
            if gro and (header.controllen or header.flags):
                ancdata = self.ancillary(i, header.controllen)
                unpacked = self.unpack_gro(data, ancdata, header.flags, self.size)
                if isinstance(unpacked, list):
                    packets.extend(unpacked)
                    continue
            packets.append(data)

    def ancillary(self, slot: int, length: int) -> list[tuple[int, int, bytes]]:
        block = self.control[slot].raw
        offset = 0
        end = min(length, len(block))
        records = []
        while offset + _CMSG.size <= end:
            size, level, kind = _CMSG.unpack_from(block, offset)
            if not _CMSG.size <= size <= end - offset:
                break
            records.append((level, kind, block[offset + _CMSG.size : offset + size]))
            offset += socket.CMSG_SPACE(size - _CMSG.size)
        return records


def _syscall_unavailable(code: int) -> bool:
    if code == errno.ENOSYS:
        return True
    # Some sandboxes deny the syscall even for an invalid fd.
    return (
        code in (errno.EPERM, errno.EACCES)
        and _recvmmsg(-1, ctypes.byref(_MMsgHdr()), 1, _DONTWAIT, None) < 0
        and ctypes.get_errno() == code
    )
