"""shannon integration for OKTIMAS.

shannon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KeygraphHQ/shannon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHANNON_URL',)
_SHANNON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHANNON_ENDPOINT = _val
        break
_SHANNON_AVAILABLE = bool(_SHANNON_ENDPOINT)
_SHANNON_IMPORT_ERROR = None if _SHANNON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shannon adapter"
)


_logger = logging.getLogger("oktimas.shannon")


def is_shannon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHANNON_AVAILABLE


def shannon_memory_add(text: str, namespace: str = "shannon") -> str:
    """Store a note in the OKTIMAS memory layer under the shannon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shannon_memory_search(query: str, namespace: str = "shannon", k: int = 3) -> list:
    """Search OKTIMAS memory for shannon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shannon_get_info() -> dict:
    """Return shannon integration info for discovery/registry."""
    return {
        "name": "shannon",
        "repo": "https://github.com/KeygraphHQ/shannon",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHANNON_AVAILABLE,
        "load_error": _SHANNON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shannon_available",
            "shannon_memory_add",
            "shannon_memory_search",
        ],
    }


__all__ = [
    "is_shannon_available",
    "shannon_memory_add",
    "shannon_memory_search",
    "shannon_get_info",
]

if _SHANNON_AVAILABLE:
    _logger.info("shannon adapter configured")
else:
    _logger.debug("shannon adapter not configured")
