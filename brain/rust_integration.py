"""Rust integration for OKTIMAS.

Rust (unverified) [516] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rust-lang/rust

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RUST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUST_ENDPOINT = _val
        break
_RUST_AVAILABLE = bool(_RUST_ENDPOINT)
_RUST_IMPORT_ERROR = None if _RUST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rust adapter"
)


_logger = logging.getLogger("oktimas.rust")


def is_rust_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUST_AVAILABLE


def rust_memory_add(text: str, namespace: str = "rust") -> str:
    """Store a note in the OKTIMAS memory layer under the Rust namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rust_memory_search(query: str, namespace: str = "rust", k: int = 3) -> list:
    """Search OKTIMAS memory for Rust notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rust_get_info() -> dict:
    """Return Rust integration info for discovery/registry."""
    return {
        "name": "Rust",
        "repo": "https://github.com/rust-lang/rust",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUST_AVAILABLE,
        "load_error": _RUST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rust_available",
            "rust_memory_add",
            "rust_memory_search",
        ],
    }


__all__ = [
    "is_rust_available",
    "rust_memory_add",
    "rust_memory_search",
    "rust_get_info",
]

if _RUST_AVAILABLE:
    _logger.info("Rust adapter configured")
else:
    _logger.debug("Rust adapter not configured")
