"""wger integration for OKTIMAS.

wger (unverified) [1345] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wger-project/wger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WGER_ENDPOINT = _val
        break
_WGER_AVAILABLE = bool(_WGER_ENDPOINT)
_WGER_IMPORT_ERROR = None if _WGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wger adapter"
)


_logger = logging.getLogger("oktimas.wger")


def is_wger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WGER_AVAILABLE


def wger_memory_add(text: str, namespace: str = "wger") -> str:
    """Store a note in the OKTIMAS memory layer under the wger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wger_memory_search(query: str, namespace: str = "wger", k: int = 3) -> list:
    """Search OKTIMAS memory for wger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wger_get_info() -> dict:
    """Return wger integration info for discovery/registry."""
    return {
        "name": "wger",
        "repo": "https://github.com/wger-project/wger",
        "license": "unverified",
        "kind": "adapter",
        "available": _WGER_AVAILABLE,
        "load_error": _WGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wger_available",
            "wger_memory_add",
            "wger_memory_search",
        ],
    }


__all__ = [
    "is_wger_available",
    "wger_memory_add",
    "wger_memory_search",
    "wger_get_info",
]

if _WGER_AVAILABLE:
    _logger.info("wger adapter configured")
else:
    _logger.debug("wger adapter not configured")
