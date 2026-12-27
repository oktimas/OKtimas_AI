"""ONEARMY/academy integration for OKTIMAS.

ONEARMY/academy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ONEARMY/academy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONEARMY_ACADEMY_URL',)
_ONEARMY_ACADEMY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONEARMY_ACADEMY_ENDPOINT = _val
        break
_ONEARMY_ACADEMY_AVAILABLE = bool(_ONEARMY_ACADEMY_ENDPOINT)
_ONEARMY_ACADEMY_IMPORT_ERROR = None if _ONEARMY_ACADEMY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ONEARMY/academy adapter"
)


_logger = logging.getLogger("oktimas.onearmy_academy")


def is_onearmy_academy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONEARMY_ACADEMY_AVAILABLE


def onearmy_academy_memory_add(text: str, namespace: str = "onearmy_academy") -> str:
    """Store a note in the OKTIMAS memory layer under the ONEARMY/academy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onearmy_academy_memory_search(query: str, namespace: str = "onearmy_academy", k: int = 3) -> list:
    """Search OKTIMAS memory for ONEARMY/academy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onearmy_academy_get_info() -> dict:
    """Return ONEARMY/academy integration info for discovery/registry."""
    return {
        "name": "ONEARMY/academy",
        "repo": "https://github.com/ONEARMY/academy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONEARMY_ACADEMY_AVAILABLE,
        "load_error": _ONEARMY_ACADEMY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onearmy_academy_available",
            "onearmy_academy_memory_add",
            "onearmy_academy_memory_search",
        ],
    }


__all__ = [
    "is_onearmy_academy_available",
    "onearmy_academy_memory_add",
    "onearmy_academy_memory_search",
    "onearmy_academy_get_info",
]

if _ONEARMY_ACADEMY_AVAILABLE:
    _logger.info("ONEARMY/academy adapter configured")
else:
    _logger.debug("ONEARMY/academy adapter not configured")
