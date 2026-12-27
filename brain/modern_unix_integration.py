"""modern-unix integration for OKTIMAS.

modern-unix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ibraheemdev/modern-unix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODERN_UNIX_URL',)
_MODERN_UNIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODERN_UNIX_ENDPOINT = _val
        break
_MODERN_UNIX_AVAILABLE = bool(_MODERN_UNIX_ENDPOINT)
_MODERN_UNIX_IMPORT_ERROR = None if _MODERN_UNIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the modern-unix adapter"
)


_logger = logging.getLogger("oktimas.modern_unix")


def is_modern_unix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODERN_UNIX_AVAILABLE


def modern_unix_memory_add(text: str, namespace: str = "modern_unix") -> str:
    """Store a note in the OKTIMAS memory layer under the modern-unix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modern_unix_memory_search(query: str, namespace: str = "modern_unix", k: int = 3) -> list:
    """Search OKTIMAS memory for modern-unix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modern_unix_get_info() -> dict:
    """Return modern-unix integration info for discovery/registry."""
    return {
        "name": "modern-unix",
        "repo": "https://github.com/ibraheemdev/modern-unix",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODERN_UNIX_AVAILABLE,
        "load_error": _MODERN_UNIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_modern_unix_available",
            "modern_unix_memory_add",
            "modern_unix_memory_search",
        ],
    }


__all__ = [
    "is_modern_unix_available",
    "modern_unix_memory_add",
    "modern_unix_memory_search",
    "modern_unix_get_info",
]

if _MODERN_UNIX_AVAILABLE:
    _logger.info("modern-unix adapter configured")
else:
    _logger.debug("modern-unix adapter not configured")
