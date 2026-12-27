"""rust-libp2p integration for OKTIMAS.

rust-libp2p (unverified) [248] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/libp2p/rust-libp2p

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUST_LIBP2P_URL',)
_RUST_LIBP2P_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUST_LIBP2P_ENDPOINT = _val
        break
_RUST_LIBP2P_AVAILABLE = bool(_RUST_LIBP2P_ENDPOINT)
_RUST_LIBP2P_IMPORT_ERROR = None if _RUST_LIBP2P_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rust-libp2p adapter"
)


_logger = logging.getLogger("oktimas.rust_libp2p")


def is_rust_libp2p_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUST_LIBP2P_AVAILABLE


def rust_libp2p_memory_add(text: str, namespace: str = "rust_libp2p") -> str:
    """Store a note in the OKTIMAS memory layer under the rust-libp2p namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rust_libp2p_memory_search(query: str, namespace: str = "rust_libp2p", k: int = 3) -> list:
    """Search OKTIMAS memory for rust-libp2p notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rust_libp2p_get_info() -> dict:
    """Return rust-libp2p integration info for discovery/registry."""
    return {
        "name": "rust-libp2p",
        "repo": "https://github.com/libp2p/rust-libp2p",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUST_LIBP2P_AVAILABLE,
        "load_error": _RUST_LIBP2P_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rust_libp2p_available",
            "rust_libp2p_memory_add",
            "rust_libp2p_memory_search",
        ],
    }


__all__ = [
    "is_rust_libp2p_available",
    "rust_libp2p_memory_add",
    "rust_libp2p_memory_search",
    "rust_libp2p_get_info",
]

if _RUST_LIBP2P_AVAILABLE:
    _logger.info("rust-libp2p adapter configured")
else:
    _logger.debug("rust-libp2p adapter not configured")
