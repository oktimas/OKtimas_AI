"""agy-fast integration for OKTIMAS.

agy-fast (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/INK-Q/agy-fast

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGY_FAST_URL',)
_AGY_FAST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGY_FAST_ENDPOINT = _val
        break
_AGY_FAST_AVAILABLE = bool(_AGY_FAST_ENDPOINT)
_AGY_FAST_IMPORT_ERROR = None if _AGY_FAST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agy-fast adapter"
)


_logger = logging.getLogger("oktimas.agy_fast")


def is_agy_fast_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGY_FAST_AVAILABLE


def agy_fast_memory_add(text: str, namespace: str = "agy_fast") -> str:
    """Store a note in the OKTIMAS memory layer under the agy-fast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agy_fast_memory_search(query: str, namespace: str = "agy_fast", k: int = 3) -> list:
    """Search OKTIMAS memory for agy-fast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agy_fast_get_info() -> dict:
    """Return agy-fast integration info for discovery/registry."""
    return {
        "name": "agy-fast",
        "repo": "https://github.com/INK-Q/agy-fast",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGY_FAST_AVAILABLE,
        "load_error": _AGY_FAST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agy_fast_available",
            "agy_fast_memory_add",
            "agy_fast_memory_search",
        ],
    }


__all__ = [
    "is_agy_fast_available",
    "agy_fast_memory_add",
    "agy_fast_memory_search",
    "agy_fast_get_info",
]

if _AGY_FAST_AVAILABLE:
    _logger.info("agy-fast adapter configured")
else:
    _logger.debug("agy-fast adapter not configured")
