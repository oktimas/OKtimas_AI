"""rust-anything integration for OKTIMAS.

rust-anything (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/erkamyaman/rust-anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUST_ANYTHING_URL',)
_RUST_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUST_ANYTHING_ENDPOINT = _val
        break
_RUST_ANYTHING_AVAILABLE = bool(_RUST_ANYTHING_ENDPOINT)
_RUST_ANYTHING_IMPORT_ERROR = None if _RUST_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rust-anything adapter"
)


_logger = logging.getLogger("oktimas.rust_anything")


def is_rust_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUST_ANYTHING_AVAILABLE


def rust_anything_memory_add(text: str, namespace: str = "rust_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the rust-anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rust_anything_memory_search(query: str, namespace: str = "rust_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for rust-anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rust_anything_get_info() -> dict:
    """Return rust-anything integration info for discovery/registry."""
    return {
        "name": "rust-anything",
        "repo": "https://github.com/erkamyaman/rust-anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUST_ANYTHING_AVAILABLE,
        "load_error": _RUST_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rust_anything_available",
            "rust_anything_memory_add",
            "rust_anything_memory_search",
        ],
    }


__all__ = [
    "is_rust_anything_available",
    "rust_anything_memory_add",
    "rust_anything_memory_search",
    "rust_anything_get_info",
]

if _RUST_ANYTHING_AVAILABLE:
    _logger.info("rust-anything adapter configured")
else:
    _logger.debug("rust-anything adapter not configured")
