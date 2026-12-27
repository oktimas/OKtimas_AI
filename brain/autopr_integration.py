"""AutoPR integration for OKTIMAS.

AutoPR (MIT) [40] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/irgolic/AutoPR

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOPR_URL',)
_AUTOPR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOPR_ENDPOINT = _val
        break
_AUTOPR_AVAILABLE = bool(_AUTOPR_ENDPOINT)
_AUTOPR_IMPORT_ERROR = None if _AUTOPR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoPR adapter"
)


_logger = logging.getLogger("oktimas.autopr")


def is_autopr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOPR_AVAILABLE


def autopr_memory_add(text: str, namespace: str = "autopr") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoPR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autopr_memory_search(query: str, namespace: str = "autopr", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoPR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autopr_get_info() -> dict:
    """Return AutoPR integration info for discovery/registry."""
    return {
        "name": "AutoPR",
        "repo": "https://github.com/irgolic/AutoPR",
        "license": "MIT",
        "kind": "adapter",
        "available": _AUTOPR_AVAILABLE,
        "load_error": _AUTOPR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autopr_available",
            "autopr_memory_add",
            "autopr_memory_search",
        ],
    }


__all__ = [
    "is_autopr_available",
    "autopr_memory_add",
    "autopr_memory_search",
    "autopr_get_info",
]

if _AUTOPR_AVAILABLE:
    _logger.info("AutoPR adapter configured")
else:
    _logger.debug("AutoPR adapter not configured")
