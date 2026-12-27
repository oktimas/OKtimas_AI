"""onedev integration for OKTIMAS.

onedev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theonedev/onedev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONEDEV_URL',)
_ONEDEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONEDEV_ENDPOINT = _val
        break
_ONEDEV_AVAILABLE = bool(_ONEDEV_ENDPOINT)
_ONEDEV_IMPORT_ERROR = None if _ONEDEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the onedev adapter"
)


_logger = logging.getLogger("oktimas.onedev")


def is_onedev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONEDEV_AVAILABLE


def onedev_memory_add(text: str, namespace: str = "onedev") -> str:
    """Store a note in the OKTIMAS memory layer under the onedev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onedev_memory_search(query: str, namespace: str = "onedev", k: int = 3) -> list:
    """Search OKTIMAS memory for onedev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onedev_get_info() -> dict:
    """Return onedev integration info for discovery/registry."""
    return {
        "name": "onedev",
        "repo": "https://github.com/theonedev/onedev",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONEDEV_AVAILABLE,
        "load_error": _ONEDEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onedev_available",
            "onedev_memory_add",
            "onedev_memory_search",
        ],
    }


__all__ = [
    "is_onedev_available",
    "onedev_memory_add",
    "onedev_memory_search",
    "onedev_get_info",
]

if _ONEDEV_AVAILABLE:
    _logger.info("onedev adapter configured")
else:
    _logger.debug("onedev adapter not configured")
