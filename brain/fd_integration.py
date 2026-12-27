"""fd integration for OKTIMAS.

fd (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sharkdp/fd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FD_URL',)
_FD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FD_ENDPOINT = _val
        break
_FD_AVAILABLE = bool(_FD_ENDPOINT)
_FD_IMPORT_ERROR = None if _FD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fd adapter"
)


_logger = logging.getLogger("oktimas.fd")


def is_fd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FD_AVAILABLE


def fd_memory_add(text: str, namespace: str = "fd") -> str:
    """Store a note in the OKTIMAS memory layer under the fd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fd_memory_search(query: str, namespace: str = "fd", k: int = 3) -> list:
    """Search OKTIMAS memory for fd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fd_get_info() -> dict:
    """Return fd integration info for discovery/registry."""
    return {
        "name": "fd",
        "repo": "https://github.com/sharkdp/fd",
        "license": "unverified",
        "kind": "adapter",
        "available": _FD_AVAILABLE,
        "load_error": _FD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fd_available",
            "fd_memory_add",
            "fd_memory_search",
        ],
    }


__all__ = [
    "is_fd_available",
    "fd_memory_add",
    "fd_memory_search",
    "fd_get_info",
]

if _FD_AVAILABLE:
    _logger.info("fd adapter configured")
else:
    _logger.debug("fd adapter not configured")
