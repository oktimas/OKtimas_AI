"""KiroCrew integration for OKTIMAS.

KiroCrew (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kirodotdev/kirocrew

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIROCREW_URL',)
_KIROCREW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIROCREW_ENDPOINT = _val
        break
_KIROCREW_AVAILABLE = bool(_KIROCREW_ENDPOINT)
_KIROCREW_IMPORT_ERROR = None if _KIROCREW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KiroCrew adapter"
)


_logger = logging.getLogger("oktimas.kirocrew")


def is_kirocrew_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIROCREW_AVAILABLE


def kirocrew_memory_add(text: str, namespace: str = "kirocrew") -> str:
    """Store a note in the OKTIMAS memory layer under the KiroCrew namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kirocrew_memory_search(query: str, namespace: str = "kirocrew", k: int = 3) -> list:
    """Search OKTIMAS memory for KiroCrew notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kirocrew_get_info() -> dict:
    """Return KiroCrew integration info for discovery/registry."""
    return {
        "name": "KiroCrew",
        "repo": "https://github.com/kirodotdev/kirocrew",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIROCREW_AVAILABLE,
        "load_error": _KIROCREW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kirocrew_available",
            "kirocrew_memory_add",
            "kirocrew_memory_search",
        ],
    }


__all__ = [
    "is_kirocrew_available",
    "kirocrew_memory_add",
    "kirocrew_memory_search",
    "kirocrew_get_info",
]

if _KIROCREW_AVAILABLE:
    _logger.info("KiroCrew adapter configured")
else:
    _logger.debug("KiroCrew adapter not configured")
