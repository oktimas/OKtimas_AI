"""kolide/launcher integration for OKTIMAS.

kolide/launcher (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kolide/launcher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOLIDE_LAUNCHER_URL',)
_KOLIDE_LAUNCHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOLIDE_LAUNCHER_ENDPOINT = _val
        break
_KOLIDE_LAUNCHER_AVAILABLE = bool(_KOLIDE_LAUNCHER_ENDPOINT)
_KOLIDE_LAUNCHER_IMPORT_ERROR = None if _KOLIDE_LAUNCHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kolide/launcher adapter"
)


_logger = logging.getLogger("oktimas.kolide_launcher")


def is_kolide_launcher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOLIDE_LAUNCHER_AVAILABLE


def kolide_launcher_memory_add(text: str, namespace: str = "kolide_launcher") -> str:
    """Store a note in the OKTIMAS memory layer under the kolide/launcher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kolide_launcher_memory_search(query: str, namespace: str = "kolide_launcher", k: int = 3) -> list:
    """Search OKTIMAS memory for kolide/launcher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kolide_launcher_get_info() -> dict:
    """Return kolide/launcher integration info for discovery/registry."""
    return {
        "name": "kolide/launcher",
        "repo": "https://github.com/kolide/launcher",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOLIDE_LAUNCHER_AVAILABLE,
        "load_error": _KOLIDE_LAUNCHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kolide_launcher_available",
            "kolide_launcher_memory_add",
            "kolide_launcher_memory_search",
        ],
    }


__all__ = [
    "is_kolide_launcher_available",
    "kolide_launcher_memory_add",
    "kolide_launcher_memory_search",
    "kolide_launcher_get_info",
]

if _KOLIDE_LAUNCHER_AVAILABLE:
    _logger.info("kolide/launcher adapter configured")
else:
    _logger.debug("kolide/launcher adapter not configured")
