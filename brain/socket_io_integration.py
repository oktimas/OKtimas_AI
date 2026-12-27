"""Socket.IO integration for OKTIMAS.

Socket.IO (unverified) [436] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/socketio/socket.io

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOCKET_IO_URL',)
_SOCKET_IO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOCKET_IO_ENDPOINT = _val
        break
_SOCKET_IO_AVAILABLE = bool(_SOCKET_IO_ENDPOINT)
_SOCKET_IO_IMPORT_ERROR = None if _SOCKET_IO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Socket.IO adapter"
)


_logger = logging.getLogger("oktimas.socket_io")


def is_socket_io_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOCKET_IO_AVAILABLE


def socket_io_memory_add(text: str, namespace: str = "socket_io") -> str:
    """Store a note in the OKTIMAS memory layer under the Socket.IO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def socket_io_memory_search(query: str, namespace: str = "socket_io", k: int = 3) -> list:
    """Search OKTIMAS memory for Socket.IO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def socket_io_get_info() -> dict:
    """Return Socket.IO integration info for discovery/registry."""
    return {
        "name": "Socket.IO",
        "repo": "https://github.com/socketio/socket.io",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOCKET_IO_AVAILABLE,
        "load_error": _SOCKET_IO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_socket_io_available",
            "socket_io_memory_add",
            "socket_io_memory_search",
        ],
    }


__all__ = [
    "is_socket_io_available",
    "socket_io_memory_add",
    "socket_io_memory_search",
    "socket_io_get_info",
]

if _SOCKET_IO_AVAILABLE:
    _logger.info("Socket.IO adapter configured")
else:
    _logger.debug("Socket.IO adapter not configured")
