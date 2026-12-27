"""Laravel integration for OKTIMAS.

Laravel (unverified) [511] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/laravel/laravel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LARAVEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LARAVEL_ENDPOINT = _val
        break
_LARAVEL_AVAILABLE = bool(_LARAVEL_ENDPOINT)
_LARAVEL_IMPORT_ERROR = None if _LARAVEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Laravel adapter"
)


_logger = logging.getLogger("oktimas.laravel")


def is_laravel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LARAVEL_AVAILABLE


def laravel_memory_add(text: str, namespace: str = "laravel") -> str:
    """Store a note in the OKTIMAS memory layer under the Laravel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def laravel_memory_search(query: str, namespace: str = "laravel", k: int = 3) -> list:
    """Search OKTIMAS memory for Laravel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def laravel_get_info() -> dict:
    """Return Laravel integration info for discovery/registry."""
    return {
        "name": "Laravel",
        "repo": "https://github.com/laravel/laravel",
        "license": "unverified",
        "kind": "adapter",
        "available": _LARAVEL_AVAILABLE,
        "load_error": _LARAVEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_laravel_available",
            "laravel_memory_add",
            "laravel_memory_search",
        ],
    }


__all__ = [
    "is_laravel_available",
    "laravel_memory_add",
    "laravel_memory_search",
    "laravel_get_info",
]

if _LARAVEL_AVAILABLE:
    _logger.info("Laravel adapter configured")
else:
    _logger.debug("Laravel adapter not configured")
