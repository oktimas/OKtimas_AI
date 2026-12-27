"""deltachat/deltachat-core-rust integration for OKTIMAS.

deltachat/deltachat-core-rust (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deltachat/deltachat-core-rust

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTACHAT_DELTACHAT_CORE_RUST_URL',)
_DELTACHAT_DELTACHAT_CORE_RUST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTACHAT_DELTACHAT_CORE_RUST_ENDPOINT = _val
        break
_DELTACHAT_DELTACHAT_CORE_RUST_AVAILABLE = bool(_DELTACHAT_DELTACHAT_CORE_RUST_ENDPOINT)
_DELTACHAT_DELTACHAT_CORE_RUST_IMPORT_ERROR = None if _DELTACHAT_DELTACHAT_CORE_RUST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deltachat/deltachat-core-rust adapter"
)


_logger = logging.getLogger("oktimas.deltachat_deltachat_core_rust")


def is_deltachat_deltachat_core_rust_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTACHAT_DELTACHAT_CORE_RUST_AVAILABLE


def deltachat_deltachat_core_rust_memory_add(text: str, namespace: str = "deltachat_deltachat_core_rust") -> str:
    """Store a note in the OKTIMAS memory layer under the deltachat/deltachat-core-rust namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltachat_deltachat_core_rust_memory_search(query: str, namespace: str = "deltachat_deltachat_core_rust", k: int = 3) -> list:
    """Search OKTIMAS memory for deltachat/deltachat-core-rust notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltachat_deltachat_core_rust_get_info() -> dict:
    """Return deltachat/deltachat-core-rust integration info for discovery/registry."""
    return {
        "name": "deltachat/deltachat-core-rust",
        "repo": "https://github.com/deltachat/deltachat-core-rust",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTACHAT_DELTACHAT_CORE_RUST_AVAILABLE,
        "load_error": _DELTACHAT_DELTACHAT_CORE_RUST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltachat_deltachat_core_rust_available",
            "deltachat_deltachat_core_rust_memory_add",
            "deltachat_deltachat_core_rust_memory_search",
        ],
    }


__all__ = [
    "is_deltachat_deltachat_core_rust_available",
    "deltachat_deltachat_core_rust_memory_add",
    "deltachat_deltachat_core_rust_memory_search",
    "deltachat_deltachat_core_rust_get_info",
]

if _DELTACHAT_DELTACHAT_CORE_RUST_AVAILABLE:
    _logger.info("deltachat/deltachat-core-rust adapter configured")
else:
    _logger.debug("deltachat/deltachat-core-rust adapter not configured")
