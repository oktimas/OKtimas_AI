"""johannschiffer/genesis-blackbox integration for OKTIMAS.

johannschiffer/genesis-blackbox (MIT) [1674] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/johannschiffer/genesis-blackbox

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENESIS_BLACKBOX_URL',)
_GENESIS_BLACKBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENESIS_BLACKBOX_ENDPOINT = _val
        break
_GENESIS_BLACKBOX_AVAILABLE = bool(_GENESIS_BLACKBOX_ENDPOINT)
_GENESIS_BLACKBOX_IMPORT_ERROR = None if _GENESIS_BLACKBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the johannschiffer/genesis-blackbox adapter"
)


_logger = logging.getLogger("oktimas.genesis_blackbox")


def is_genesis_blackbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENESIS_BLACKBOX_AVAILABLE


def genesis_blackbox_memory_add(text: str, namespace: str = "genesis_blackbox") -> str:
    """Store a note in the OKTIMAS memory layer under the johannschiffer/genesis-blackbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genesis_blackbox_memory_search(query: str, namespace: str = "genesis_blackbox", k: int = 3) -> list:
    """Search OKTIMAS memory for johannschiffer/genesis-blackbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genesis_blackbox_get_info() -> dict:
    """Return johannschiffer/genesis-blackbox integration info for discovery/registry."""
    return {
        "name": "johannschiffer/genesis-blackbox",
        "repo": "https://github.com/johannschiffer/genesis-blackbox",
        "license": "MIT",
        "kind": "adapter",
        "available": _GENESIS_BLACKBOX_AVAILABLE,
        "load_error": _GENESIS_BLACKBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genesis_blackbox_available",
            "genesis_blackbox_memory_add",
            "genesis_blackbox_memory_search",
        ],
    }


__all__ = [
    "is_genesis_blackbox_available",
    "genesis_blackbox_memory_add",
    "genesis_blackbox_memory_search",
    "genesis_blackbox_get_info",
]

if _GENESIS_BLACKBOX_AVAILABLE:
    _logger.info("johannschiffer/genesis-blackbox adapter configured")
else:
    _logger.debug("johannschiffer/genesis-blackbox adapter not configured")
