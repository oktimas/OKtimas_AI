"""go-libp2p integration for OKTIMAS.

go-libp2p (unverified) [247] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/libp2p/go-libp2p

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_LIBP2P_URL',)
_GO_LIBP2P_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_LIBP2P_ENDPOINT = _val
        break
_GO_LIBP2P_AVAILABLE = bool(_GO_LIBP2P_ENDPOINT)
_GO_LIBP2P_IMPORT_ERROR = None if _GO_LIBP2P_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-libp2p adapter"
)


_logger = logging.getLogger("oktimas.go_libp2p")


def is_go_libp2p_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_LIBP2P_AVAILABLE


def go_libp2p_memory_add(text: str, namespace: str = "go_libp2p") -> str:
    """Store a note in the OKTIMAS memory layer under the go-libp2p namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_libp2p_memory_search(query: str, namespace: str = "go_libp2p", k: int = 3) -> list:
    """Search OKTIMAS memory for go-libp2p notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_libp2p_get_info() -> dict:
    """Return go-libp2p integration info for discovery/registry."""
    return {
        "name": "go-libp2p",
        "repo": "https://github.com/libp2p/go-libp2p",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_LIBP2P_AVAILABLE,
        "load_error": _GO_LIBP2P_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_libp2p_available",
            "go_libp2p_memory_add",
            "go_libp2p_memory_search",
        ],
    }


__all__ = [
    "is_go_libp2p_available",
    "go_libp2p_memory_add",
    "go_libp2p_memory_search",
    "go_libp2p_get_info",
]

if _GO_LIBP2P_AVAILABLE:
    _logger.info("go-libp2p adapter configured")
else:
    _logger.debug("go-libp2p adapter not configured")
