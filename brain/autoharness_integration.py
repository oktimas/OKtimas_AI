"""autoharness integration for OKTIMAS.

autoharness (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tigerless-labs/autoharness

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOHARNESS_URL',)
_AUTOHARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOHARNESS_ENDPOINT = _val
        break
_AUTOHARNESS_AVAILABLE = bool(_AUTOHARNESS_ENDPOINT)
_AUTOHARNESS_IMPORT_ERROR = None if _AUTOHARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the autoharness adapter"
)


_logger = logging.getLogger("oktimas.autoharness")


def is_autoharness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOHARNESS_AVAILABLE


def autoharness_memory_add(text: str, namespace: str = "autoharness") -> str:
    """Store a note in the OKTIMAS memory layer under the autoharness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoharness_memory_search(query: str, namespace: str = "autoharness", k: int = 3) -> list:
    """Search OKTIMAS memory for autoharness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoharness_get_info() -> dict:
    """Return autoharness integration info for discovery/registry."""
    return {
        "name": "autoharness",
        "repo": "https://github.com/tigerless-labs/autoharness",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOHARNESS_AVAILABLE,
        "load_error": _AUTOHARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoharness_available",
            "autoharness_memory_add",
            "autoharness_memory_search",
        ],
    }


__all__ = [
    "is_autoharness_available",
    "autoharness_memory_add",
    "autoharness_memory_search",
    "autoharness_get_info",
]

if _AUTOHARNESS_AVAILABLE:
    _logger.info("autoharness adapter configured")
else:
    _logger.debug("autoharness adapter not configured")
