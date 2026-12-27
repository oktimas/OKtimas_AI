"""wttr.in integration for OKTIMAS.

wttr.in (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chubin/wttr.in

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WTTR_IN_URL',)
_WTTR_IN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WTTR_IN_ENDPOINT = _val
        break
_WTTR_IN_AVAILABLE = bool(_WTTR_IN_ENDPOINT)
_WTTR_IN_IMPORT_ERROR = None if _WTTR_IN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wttr.in adapter"
)


_logger = logging.getLogger("oktimas.wttr_in")


def is_wttr_in_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WTTR_IN_AVAILABLE


def wttr_in_memory_add(text: str, namespace: str = "wttr_in") -> str:
    """Store a note in the OKTIMAS memory layer under the wttr.in namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wttr_in_memory_search(query: str, namespace: str = "wttr_in", k: int = 3) -> list:
    """Search OKTIMAS memory for wttr.in notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wttr_in_get_info() -> dict:
    """Return wttr.in integration info for discovery/registry."""
    return {
        "name": "wttr.in",
        "repo": "https://github.com/chubin/wttr.in",
        "license": "unverified",
        "kind": "adapter",
        "available": _WTTR_IN_AVAILABLE,
        "load_error": _WTTR_IN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wttr_in_available",
            "wttr_in_memory_add",
            "wttr_in_memory_search",
        ],
    }


__all__ = [
    "is_wttr_in_available",
    "wttr_in_memory_add",
    "wttr_in_memory_search",
    "wttr_in_get_info",
]

if _WTTR_IN_AVAILABLE:
    _logger.info("wttr.in adapter configured")
else:
    _logger.debug("wttr.in adapter not configured")
