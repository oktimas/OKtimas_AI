"""Light-R1 integration for OKTIMAS.

Light-R1 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qihoo360/light-r1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHT_R1_URL',)
_LIGHT_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHT_R1_ENDPOINT = _val
        break
_LIGHT_R1_AVAILABLE = bool(_LIGHT_R1_ENDPOINT)
_LIGHT_R1_IMPORT_ERROR = None if _LIGHT_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Light-R1 adapter"
)


_logger = logging.getLogger("oktimas.light_r1")


def is_light_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHT_R1_AVAILABLE


def light_r1_memory_add(text: str, namespace: str = "light_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the Light-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def light_r1_memory_search(query: str, namespace: str = "light_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for Light-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def light_r1_get_info() -> dict:
    """Return Light-R1 integration info for discovery/registry."""
    return {
        "name": "Light-R1",
        "repo": "https://github.com/qihoo360/light-r1",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHT_R1_AVAILABLE,
        "load_error": _LIGHT_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_light_r1_available",
            "light_r1_memory_add",
            "light_r1_memory_search",
        ],
    }


__all__ = [
    "is_light_r1_available",
    "light_r1_memory_add",
    "light_r1_memory_search",
    "light_r1_get_info",
]

if _LIGHT_R1_AVAILABLE:
    _logger.info("Light-R1 adapter configured")
else:
    _logger.debug("Light-R1 adapter not configured")
