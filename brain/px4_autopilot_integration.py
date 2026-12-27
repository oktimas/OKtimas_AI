"""PX4/PX4-Autopilot integration for OKTIMAS.

PX4/PX4-Autopilot (unverified) [1278] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PX4/PX4-Autopilot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PX4_AUTOPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PX4_AUTOPILOT_ENDPOINT = _val
        break
_PX4_AUTOPILOT_AVAILABLE = bool(_PX4_AUTOPILOT_ENDPOINT)
_PX4_AUTOPILOT_IMPORT_ERROR = None if _PX4_AUTOPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PX4/PX4-Autopilot adapter"
)


_logger = logging.getLogger("oktimas.px4_autopilot")


def is_px4_autopilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PX4_AUTOPILOT_AVAILABLE


def px4_autopilot_memory_add(text: str, namespace: str = "px4_autopilot") -> str:
    """Store a note in the OKTIMAS memory layer under the PX4/PX4-Autopilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def px4_autopilot_memory_search(query: str, namespace: str = "px4_autopilot", k: int = 3) -> list:
    """Search OKTIMAS memory for PX4/PX4-Autopilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def px4_autopilot_get_info() -> dict:
    """Return PX4/PX4-Autopilot integration info for discovery/registry."""
    return {
        "name": "PX4/PX4-Autopilot",
        "repo": "https://github.com/PX4/PX4-Autopilot",
        "license": "unverified",
        "kind": "adapter",
        "available": _PX4_AUTOPILOT_AVAILABLE,
        "load_error": _PX4_AUTOPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_px4_autopilot_available",
            "px4_autopilot_memory_add",
            "px4_autopilot_memory_search",
        ],
    }


__all__ = [
    "is_px4_autopilot_available",
    "px4_autopilot_memory_add",
    "px4_autopilot_memory_search",
    "px4_autopilot_get_info",
]

if _PX4_AUTOPILOT_AVAILABLE:
    _logger.info("PX4/PX4-Autopilot adapter configured")
else:
    _logger.debug("PX4/PX4-Autopilot adapter not configured")
