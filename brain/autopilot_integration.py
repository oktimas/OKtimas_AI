"""autopilot integration for OKTIMAS.

autopilot (unverified) [33] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fjrdomingues/autopilot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOPILOT_URL',)
_AUTOPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOPILOT_ENDPOINT = _val
        break
_AUTOPILOT_AVAILABLE = bool(_AUTOPILOT_ENDPOINT)
_AUTOPILOT_IMPORT_ERROR = None if _AUTOPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the autopilot adapter"
)


_logger = logging.getLogger("oktimas.autopilot")


def is_autopilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOPILOT_AVAILABLE


def autopilot_memory_add(text: str, namespace: str = "autopilot") -> str:
    """Store a note in the OKTIMAS memory layer under the autopilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autopilot_memory_search(query: str, namespace: str = "autopilot", k: int = 3) -> list:
    """Search OKTIMAS memory for autopilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autopilot_get_info() -> dict:
    """Return autopilot integration info for discovery/registry."""
    return {
        "name": "autopilot",
        "repo": "https://github.com/fjrdomingues/autopilot",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOPILOT_AVAILABLE,
        "load_error": _AUTOPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autopilot_available",
            "autopilot_memory_add",
            "autopilot_memory_search",
        ],
    }


__all__ = [
    "is_autopilot_available",
    "autopilot_memory_add",
    "autopilot_memory_search",
    "autopilot_get_info",
]

if _AUTOPILOT_AVAILABLE:
    _logger.info("autopilot adapter configured")
else:
    _logger.debug("autopilot adapter not configured")
