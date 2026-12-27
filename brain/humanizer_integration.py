"""humanizer integration for OKTIMAS.

humanizer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/blader/humanizer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUMANIZER_URL',)
_HUMANIZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUMANIZER_ENDPOINT = _val
        break
_HUMANIZER_AVAILABLE = bool(_HUMANIZER_ENDPOINT)
_HUMANIZER_IMPORT_ERROR = None if _HUMANIZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the humanizer adapter"
)


_logger = logging.getLogger("oktimas.humanizer")


def is_humanizer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUMANIZER_AVAILABLE


def humanizer_memory_add(text: str, namespace: str = "humanizer") -> str:
    """Store a note in the OKTIMAS memory layer under the humanizer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def humanizer_memory_search(query: str, namespace: str = "humanizer", k: int = 3) -> list:
    """Search OKTIMAS memory for humanizer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def humanizer_get_info() -> dict:
    """Return humanizer integration info for discovery/registry."""
    return {
        "name": "humanizer",
        "repo": "https://github.com/blader/humanizer",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUMANIZER_AVAILABLE,
        "load_error": _HUMANIZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_humanizer_available",
            "humanizer_memory_add",
            "humanizer_memory_search",
        ],
    }


__all__ = [
    "is_humanizer_available",
    "humanizer_memory_add",
    "humanizer_memory_search",
    "humanizer_get_info",
]

if _HUMANIZER_AVAILABLE:
    _logger.info("humanizer adapter configured")
else:
    _logger.debug("humanizer adapter not configured")
