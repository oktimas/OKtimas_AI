"""johannesjo/super-productivity integration for OKTIMAS.

johannesjo/super-productivity (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/johannesjo/super-productivity

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOHANNESJO_SUPER_PRODUCTIVITY_URL',)
_JOHANNESJO_SUPER_PRODUCTIVITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOHANNESJO_SUPER_PRODUCTIVITY_ENDPOINT = _val
        break
_JOHANNESJO_SUPER_PRODUCTIVITY_AVAILABLE = bool(_JOHANNESJO_SUPER_PRODUCTIVITY_ENDPOINT)
_JOHANNESJO_SUPER_PRODUCTIVITY_IMPORT_ERROR = None if _JOHANNESJO_SUPER_PRODUCTIVITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the johannesjo/super-productivity adapter"
)


_logger = logging.getLogger("oktimas.johannesjo_super_productivity")


def is_johannesjo_super_productivity_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOHANNESJO_SUPER_PRODUCTIVITY_AVAILABLE


def johannesjo_super_productivity_memory_add(text: str, namespace: str = "johannesjo_super_productivity") -> str:
    """Store a note in the OKTIMAS memory layer under the johannesjo/super-productivity namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def johannesjo_super_productivity_memory_search(query: str, namespace: str = "johannesjo_super_productivity", k: int = 3) -> list:
    """Search OKTIMAS memory for johannesjo/super-productivity notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def johannesjo_super_productivity_get_info() -> dict:
    """Return johannesjo/super-productivity integration info for discovery/registry."""
    return {
        "name": "johannesjo/super-productivity",
        "repo": "https://github.com/johannesjo/super-productivity",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOHANNESJO_SUPER_PRODUCTIVITY_AVAILABLE,
        "load_error": _JOHANNESJO_SUPER_PRODUCTIVITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_johannesjo_super_productivity_available",
            "johannesjo_super_productivity_memory_add",
            "johannesjo_super_productivity_memory_search",
        ],
    }


__all__ = [
    "is_johannesjo_super_productivity_available",
    "johannesjo_super_productivity_memory_add",
    "johannesjo_super_productivity_memory_search",
    "johannesjo_super_productivity_get_info",
]

if _JOHANNESJO_SUPER_PRODUCTIVITY_AVAILABLE:
    _logger.info("johannesjo/super-productivity adapter configured")
else:
    _logger.debug("johannesjo/super-productivity adapter not configured")
