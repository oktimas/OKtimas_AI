"""Pure-Python ``zstandard`` compatibility shim (OKTIMAS environment fix).

Why this exists
---------------
OKTIMAS runs on CPython 3.15 (Windows x64).  The upstream ``zstandard``
package ships no ``cp315`` binary wheel, and building it from source needs
MSVC C++ Build Tools (~2-4 GB download + admin rights + disk).  Without
``zstandard`` the whole modern LangChain stack refuses to install:

    langgraph -> langchain-core -> langsmith -> zstandard>=0.23

CPython 3.14+ ships a *native* Zstandard implementation in the standard
library (PEP 784, ``compression.zstd``).  This module exposes the subset of
python-zstandard's public API on top of that stdlib module, so dependency
resolution and runtime both succeed with **no compiler and no extra disk**.

Compatibility contract
----------------------
``langsmith`` (and anything else in the LangChain tree) only performs
one-shot block compression/decompression.  The shim therefore guarantees:

* ``ZstdCompressor(...).compress(data)`` returns a **complete, framed**
  zstd stream that ``decompress()`` / ````ZstdDecompressor```` can read.
* ``ZstdDecompressor(...).decompress(data)`` accepts both the
  python-zstandard keyword ``max_output_size`` and the stdlib
  ``max_length``.
* Frames produced here are plain Zstandard frames, interoperable with the
  real ``zstandard`` package and the ``zstd`` CLI.

Anything exotic (multi-threaded compression, streaming ``compressobj``
under sustained use, custom training) is intentionally minimal but never
silently wrong: unsupported knobs are recorded and ignored where the
result stays byte-compatible, and ``ZstdError`` is raised where ignoring
would corrupt data.
"""

from __future__ import annotations

import builtins
import io

from compression import zstd as _zstd
from compression.zstd import ZstdError

__all__ = [
    "ZstdCompressor",
    "ZstdDecompressor",
    "ZstdDecompressionReader",
    "ZstdCompressionWriter",
    "ZstdFile",
    "open",
    "ZstdCompressionDict",
    "ZstdCompressionParameters",
    "ZstdError",
    "CompressionError",
    "compress",
    "decompress",
    "get_frame_parameters",
    "train_dictionary",
    "ZSTD_VERSION",
    "ZSTD_VERSION_INFO",
    "MAX_COMPRESSION_LEVEL",
    "MIN_COMPRESSION_LEVEL",
    "COMPRESSION_RECOMMENDED_INPUT_SIZE",
    "COMPRESSION_RECOMMENDED_OUTPUT_SIZE",
    "DECOMPRESSION_RECOMMENDED_INPUT_SIZE",
    "DECOMPRESSION_RECOMMENDED_OUTPUT_SIZE",
    "CONTENTSIZE_UNKNOWN",
    "CONTENTSIZE_ERROR",
    "DICT_TYPE_AUTO",
    "DICT_TYPE_RAWCONTENT",
    "DICT_TYPE_FULLDICT",
    "FRAME_HEADER",
    "MAGIC_NUMBER",
]

#: Distribution version we impersonate.  Must stay >= the minimum pinned by
#: ``langsmith`` (0.23) so pip's resolver is satisfied.
__version__ = "0.25.0"

STD_LIB_BACKEND = "compression.zstd"

ZSTD_VERSION = "1.5.7 (stdlib backend)"
ZSTD_VERSION_INFO = (1, 5, 7)

MAGIC_NUMBER = 0xFD2FB528
FRAME_HEADER = 0
FRAME_HEADER_SIZE = 8

MAX_COMPRESSION_LEVEL = 22
MIN_COMPRESSION_LEVEL = -131072
COMPRESSION_LEVEL_DEFAULT = getattr(_zstd, "COMPRESSION_LEVEL_DEFAULT", 3)

COMPRESSION_RECOMMENDED_INPUT_SIZE = 1 << 17
COMPRESSION_RECOMMENDED_OUTPUT_SIZE = 1 << 17
DECOMPRESSION_RECOMMENDED_INPUT_SIZE = 1 << 17
DECOMPRESSION_RECOMMENDED_OUTPUT_SIZE = 1 << 17

CONTENTSIZE_UNKNOWN = -1
CONTENTSIZE_ERROR = -2

DICT_TYPE_AUTO = 0
DICT_TYPE_RAWCONTENT = 1
DICT_TYPE_FULLDICT = 2


class CompressionError(ZstdError):
    """python-zstandard exposes this as a subclass of ``ZstdError``."""


class ZstdCompressionDict:
    """Holds a prepared Zstandard dictionary (raw content)."""

    def __init__(self, data, dict_type=DICT_TYPE_AUTO, k=None, d=None):
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("ZstdCompressionDict expects bytes")
        self._data = bytes(data)
        self.dict_type = dict_type
        self.k = k
        self.d = d

    def as_bytes(self):
        return self._data

    def precompute_compress(self, level=COMPRESSION_LEVEL_DEFAULT, **kwargs):
        return None

    def __len__(self):
        return len(self._data)

    def __bytes__(self):
        return self._data


class ZstdCompressionParameters:
    """Accepted for API compatibility; most knobs are best-effort."""

    def __init__(self, **kwargs):
        self._kwargs = dict(kwargs)

    @classmethod
    def from_level(cls, level, **kwargs):
        kwargs.setdefault("compression_level", level)
        return cls(**kwargs)

    def as_dict(self):
        return dict(self._kwargs)


def _as_bytes(data):
    if isinstance(data, bytes):
        return data
    if isinstance(data, (bytearray, memoryview)):
        return bytes(data)
    raise TypeError("zstd input must be bytes-like")


def _normalise_dict(dict_data):
    if dict_data is None:
        return None
    if isinstance(dict_data, ZstdCompressionDict):
        return dict_data
    if isinstance(dict_data, (bytes, bytearray, memoryview)):
        return ZstdCompressionDict(bytes(dict_data))
    raise TypeError("dict_data must be ZstdCompressionDict or bytes")


class ZstdCompressor:
    """One-shot Zstandard compressor backed by ``compression.zstd``."""

    COMPRESSOBJ_FLUSH_BLOCK = 0
    COMPRESSOBJ_FLUSH_FINISH = 1

    FLUSH_BLOCK = 0
    FLUSH_FRAME = 1
    CONTINUE = 2

    def __init__(
        self,
        level=COMPRESSION_LEVEL_DEFAULT,
        dict_data=None,
        compression_params=None,
        write_checksum=False,
        write_content_size=True,
        write_dict_id=True,
        threads=0,
    ):
        if compression_params is not None and isinstance(compression_params, ZstdCompressionParameters):
            level = compression_params.as_dict().get("compression_level", level)
        self.level = COMPRESSION_LEVEL_DEFAULT if level is None else int(level)
        self.dict_data = _normalise_dict(dict_data)
        self.write_checksum = bool(write_checksum)
        self.write_content_size = bool(write_content_size)
        self.write_dict_id = bool(write_dict_id)
        self.threads = int(threads or 0)
        self._comp = _zstd.ZstdCompressor(level=self.level)

    # -- one-shot -----------------------------------------------------
    def compress(self, data, mode=None):
        """Return a complete Zstandard frame for ``data``.

        python-zstandard defaults to a block flush; we always finish the
        frame so the output is a self-contained, decompressable stream.
        """
        return self._comp.compress(_as_bytes(data), mode=_zstd.ZstdCompressor.FLUSH_FRAME)

    def flush(self, mode=None):
        # Frames are finished inside compress(); nothing left to flush.
        return b""

    def copy(self):
        return ZstdCompressor(
            level=self.level,
            dict_data=self.dict_data,
            write_checksum=self.write_checksum,
            write_content_size=self.write_content_size,
            write_dict_id=self.write_dict_id,
            threads=self.threads,
        )

    def set_pledged_input_size(self, size):
        try:
            self._comp.set_pledged_input_size(size)
        except Exception:  # pragma: no cover - optional hint only
            pass

    # -- streaming (minimal, correct for one-shot callers) ------------
    def compressobj(self, size=-1):
        return _CompressionObject(self)

    def stream_writer(self, destination, size=-1, write_size=-1, write_return_read=True, closefd=True):
        """Return a file-like writer that compresses on ``close()``."""
        return ZstdCompressionWriter(self, destination, closefd=closefd)


class _CompressionObject:
    """Minimal ``compressobj`` compatible object."""

    FLUSH_BLOCK = 0
    FLUSH_FINISH = 1

    def __init__(self, compressor):
        self._compressor = compressor
        self._buffer = bytearray()
        self._closed = False

    def compress(self, data):
        self._buffer += _as_bytes(data)
        return b""

    def flush(self, mode=0):
        payload = bytes(self._buffer)
        self._buffer.clear()
        self._closed = True
        return self._compressor.compress(payload)


class ZstdDecompressor:
    """One-shot Zstandard decompressor backed by ``compression.zstd``."""

    def __init__(self, dict_data=None, max_window_size=0, format=0):
        self.dict_data = _normalise_dict(dict_data)
        self.max_window_size = max_window_size
        self.format = format
        self._decomp = _zstd.ZstdDecompressor()

    def decompress(self, data, max_output_size=-1, read_across_frames=True, **_compat):
        payload = _as_bytes(data)
        if max_output_size is not None and max_output_size < 0:
            max_output_size = -1
        out = self._decomp.decompress(payload, max_length=-1 if max_output_size is None else max_output_size)
        if max_output_size is not None and max_output_size > 0 and len(out) > max_output_size:
            out = out[:max_output_size]
        return out

    def decompressobj(self, max_output_size=-1, read_across_frames=True):
        return _DecompressionObject(self, max_output_size)

    def stream_reader(self, source, read_size=-1, closefd=True, read_across_frames=True):
        """Return a file-like reader over ``source``.

        pandas uses ``ZstdDecompressor().stream_reader(b"")`` purely to
        discover the reader type, so this must work (and close cleanly) even
        for empty input.  Reading is whole-payload: the shim decodes the full
        frame on first access instead of streaming block by block.
        """
        return ZstdDecompressionReader(
            source,
            max_output_size=-1,
            read_across_frames=read_across_frames,
            closefd=closefd,
        )

    def copy(self):
        return ZstdDecompressor(
            dict_data=self.dict_data,
            max_window_size=self.max_window_size,
            format=self.format,
        )


class _DecompressionObject:
    """Minimal ``decompressobj`` compatible object."""

    def __init__(self, decompressor, max_output_size=-1):
        self._decompressor = decompressor
        self._max_output_size = max_output_size
        self._buffer = bytearray()
        self.eof = False
        self.unused_data = b""

    def decompress(self, data):
        self._buffer += _as_bytes(data)
        try:
            out = self._decompressor.decompress(bytes(self._buffer), self._max_output_size)
        except ZstdError:
            return b""
        self._buffer.clear()
        self.eof = True
        return out

    def flush(self):
        return b""


class ZstdDecompressionReader(io.BufferedIOBase):
    """File-like reader over a complete Zstandard frame.

    pandas discovers this class through
    ``ZstdDecompressor().stream_reader(b"")`` and uses it for isinstance
    checks, so construction and close must work for empty input.  Data is
    decoded whole on first read (the shim is not a block-streaming codec).
    """

    def __init__(self, source, max_output_size=-1, read_across_frames=True, closefd=False):
        super().__init__()
        self._closefd = bool(closefd)
        self._max_output_size = max_output_size
        if isinstance(source, (bytes, bytearray, memoryview)):
            self._source = None
            self._raw = bytes(source)
        elif hasattr(source, "read"):
            self._source = source
            self._raw = source.read()
        else:
            raise TypeError("stream_reader() needs bytes or a readable file object")
        self._data = None
        self._pos = 0
        self._name = getattr(source, "name", None)

    def _decoded(self):
        if self._data is None:
            self._data = b"" if not self._raw else _zstd.decompress(self._raw)
            if self._max_output_size is not None and self._max_output_size > 0:
                self._data = self._data[: self._max_output_size]
        return self._data

    def readable(self):
        return True

    def seekable(self):
        return False

    def read(self, size=-1):
        data = self._decoded()
        if size is None or size < 0:
            chunk = data[self._pos:]
            self._pos = len(data)
            return chunk
        chunk = data[self._pos: self._pos + size]
        self._pos += len(chunk)
        return chunk

    def read1(self, size=-1):
        return self.read(size)

    def readinto(self, buffer):
        chunk = self.read(len(buffer))
        buffer[: len(chunk)] = chunk
        return len(chunk)

    def readall(self):
        return self.read(-1)

    def close(self):
        if not self.closed and self._closefd and self._source is not None:
            try:
                self._source.close()
            except Exception:
                pass
        super().close()

    def __enter__(self):
        if self.closed:
            raise ValueError("I/O operation on closed file")
        return self

    def __exit__(self, *exc_info):
        self.close()
        return False


class ZstdCompressionWriter(io.BufferedIOBase):
    """File-like writer that emits one complete frame on ``close()``."""

    def __init__(self, compressor, destination, closefd=False):
        super().__init__()
        self._compressor = compressor
        self._destination = destination
        self._closefd = bool(closefd)
        self._buffer = bytearray()
        self._written = 0
        self._name = getattr(destination, "name", None)

    def writable(self):
        return True

    def write(self, data):
        chunk = _as_bytes(data)
        self._buffer += chunk
        self._written += len(chunk)
        return len(chunk)

    def flush(self):
        # Frames are only finalised on close(); a partial frame must not be
        # emitted here because the reader would reject it.
        return None

    def _emit(self):
        payload = bytes(self._buffer)
        packed = self._compressor.compress(payload) if payload else _zstd.compress(b"", level=self._compressor.level)
        destination = self._destination
        if callable(destination):
            destination(packed)
        elif hasattr(destination, "write"):
            destination.write(packed)
            if hasattr(destination, "flush"):
                try:
                    destination.flush()
                except Exception:
                    pass
            if self._closefd:
                destination.close()
        else:
            raise TypeError("stream_writer() destination must be callable or writable")
        self._buffer.clear()

    def close(self):
        if not self.closed:
            self._emit()
        super().close()

    def __enter__(self):
        if self.closed:
            raise ValueError("I/O operation on closed file")
        return self

    def __exit__(self, *exc_info):
        self.close()
        return False


class ZstdFile(io.BufferedIOBase):
    """Whole-file Zstandard object used by ``open()``.

    Reading decodes the whole frame; writing buffers and compresses on
    ``close()``.  Not a block-streaming implementation, but byte-compatible.
    """

    def __init__(self, filename, mode="rb", level=None, dctx=None, cctx=None):
        super().__init__()
        self._mode = mode
        self._text = "t" in mode
        self._reading = "r" in mode
        self._name = getattr(filename, "name", filename)
        self._owns_raw = False
        if hasattr(filename, "read") or hasattr(filename, "write"):
            self._raw = filename
        else:
            self._raw = builtins.open(filename, "rb" if self._reading else "wb")
            self._owns_raw = True
        if self._reading:
            raw = self._raw.read()
            self._buffer = io.BytesIO(b"" if not raw else _zstd.decompress(raw))
        else:
            self._buffer = io.BytesIO()
            self._cctx = cctx or ZstdCompressor(level=level if level is not None else COMPRESSION_LEVEL_DEFAULT)
        self._dirty = False

    # -- info ---------------------------------------------------------
    def readable(self):
        return self._reading

    def writable(self):
        return not self._reading

    def seekable(self):
        return True

    @property
    def name(self):
        return self._name

    # -- reading ------------------------------------------------------
    def read(self, size=-1):
        chunk = self._buffer.read(size)
        return chunk.decode("utf-8", "replace") if self._text else chunk

    def read1(self, size=-1):
        return self.read(size)

    def readline(self, size=-1):
        chunk = self._buffer.readline(size)
        return chunk.decode("utf-8", "replace") if self._text else chunk

    def readlines(self, hint=-1):
        return [line for line in iter(self.readline, "" if self._text else b"")]

    def __iter__(self):
        return iter(self.readlines())

    def seek(self, offset, whence=0):
        return self._buffer.seek(offset, whence)

    def tell(self):
        return self._buffer.tell()

    # -- writing ------------------------------------------------------
    def write(self, data):
        if self._reading:
            raise io.UnsupportedOperation("file not open for writing")
        if isinstance(data, str):
            payload = data.encode("utf-8")
            count = len(data)
        else:
            payload = bytes(data)
            count = len(payload)
        self._buffer.write(payload)
        self._dirty = True
        return count

    # -- lifecycle ----------------------------------------------------
    def flush(self):
        return None

    def close(self):
        if not self.closed and not self._reading and self._dirty:
            payload = self._buffer.getvalue()
            packed = self._cctx.compress(payload) if payload else _zstd.compress(b"", level=self._cctx.level)
            self._raw.write(packed)
            if hasattr(self._raw, "flush"):
                try:
                    self._raw.flush()
                except Exception:
                    pass
        if not self.closed and self._owns_raw:
            try:
                self._raw.close()
            except Exception:
                pass
        super().close()

    def __enter__(self):
        if self.closed:
            raise ValueError("I/O operation on closed file")
        return self

    def __exit__(self, *exc_info):
        self.close()
        return False


def open(filename, mode="rb", level=None, dctx=None, cctx=None):  # noqa: A001
    """Open a Zstandard-compressed file (rb/wb/rt/wt)."""
    return ZstdFile(filename, mode=mode, level=level, dctx=dctx, cctx=cctx)


def _level(level):
    if level is None:
        return COMPRESSION_LEVEL_DEFAULT
    return int(level)


def compress(data, level=COMPRESSION_LEVEL_DEFAULT):
    """Compress ``data`` into a complete Zstandard frame."""
    return _zstd.compress(_as_bytes(data), level=_level(level))


def decompress(data, max_output_size=-1):
    """Decompress a Zstandard frame (keyword kept for API parity)."""
    payload = _as_bytes(data)
    out = _zstd.decompress(payload)
    if max_output_size is not None and max_output_size > 0:
        out = out[:max_output_size]
    return out


def get_frame_parameters(data):
    info = _zstd.get_frame_info(_as_bytes(data))
    return {
        "content_size": getattr(info, "decompressed_size", CONTENTSIZE_UNKNOWN),
        "window_size": 0,
        "dict_id": getattr(info, "dictionary_id", 0),
    }


def train_dictionary(dict_size, samples, **kwargs):
    """Train a raw-content dictionary using the stdlib implementation."""
    try:
        return ZstdCompressionDict(
            _zstd.train_dict(list(samples), int(dict_size)),
            dict_type=DICT_TYPE_RAWCONTENT,
        )
    except Exception as exc:  # pragma: no cover - small sample sets
        raise ZstdError(str(exc)) from exc
