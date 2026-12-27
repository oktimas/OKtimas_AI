"""mavlink/qgroundcontrol integration for OKTIMAS.

mavlink/qgroundcontrol (unverified) [1277] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mavlink/qgroundcontrol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QGROUNDCONTROL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QGROUNDCONTROL_ENDPOINT = _val
        break
_QGROUNDCONTROL_AVAILABLE = bool(_QGROUNDCONTROL_ENDPOINT)
_QGROUNDCONTROL_IMPORT_ERROR = None if _QGROUNDCONTROL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mavlink/qgroundcontrol adapter"
)


_logger = logging.getLogger("oktimas.qgroundcontrol")


def is_qgroundcontrol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QGROUNDCONTROL_AVAILABLE


def qgroundcontrol_memory_add(text: str, namespace: str = "qgroundcontrol") -> str:
    """Store a note in the OKTIMAS memory layer under the mavlink/qgroundcontrol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qgroundcontrol_memory_search(query: str, namespace: str = "qgroundcontrol", k: int = 3) -> list:
    """Search OKTIMAS memory for mavlink/qgroundcontrol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qgroundcontrol_get_info() -> dict:
    """Return mavlink/qgroundcontrol integration info for discovery/registry."""
    return {
        "name": "mavlink/qgroundcontrol",
        "repo": "https://github.com/mavlink/qgroundcontrol",
        "license": "unverified",
        "kind": "adapter",
        "available": _QGROUNDCONTROL_AVAILABLE,
        "load_error": _QGROUNDCONTROL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qgroundcontrol_available",
            "qgroundcontrol_memory_add",
            "qgroundcontrol_memory_search",
        ],
    }


__all__ = [
    "is_qgroundcontrol_available",
    "qgroundcontrol_memory_add",
    "qgroundcontrol_memory_search",
    "qgroundcontrol_get_info",
]

if _QGROUNDCONTROL_AVAILABLE:
    _logger.info("mavlink/qgroundcontrol adapter configured")
else:
    _logger.debug("mavlink/qgroundcontrol adapter not configured")
