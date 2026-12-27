"""AutoTS integration for OKTIMAS.

AutoTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/winedarksea/autots

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOTS_URL',)
_AUTOTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOTS_ENDPOINT = _val
        break
_AUTOTS_AVAILABLE = bool(_AUTOTS_ENDPOINT)
_AUTOTS_IMPORT_ERROR = None if _AUTOTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoTS adapter"
)


_logger = logging.getLogger("oktimas.autots")


def is_autots_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOTS_AVAILABLE


def autots_memory_add(text: str, namespace: str = "autots") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autots_memory_search(query: str, namespace: str = "autots", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autots_get_info() -> dict:
    """Return AutoTS integration info for discovery/registry."""
    return {
        "name": "AutoTS",
        "repo": "https://github.com/winedarksea/autots",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOTS_AVAILABLE,
        "load_error": _AUTOTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autots_available",
            "autots_memory_add",
            "autots_memory_search",
        ],
    }


__all__ = [
    "is_autots_available",
    "autots_memory_add",
    "autots_memory_search",
    "autots_get_info",
]

if _AUTOTS_AVAILABLE:
    _logger.info("AutoTS adapter configured")
else:
    _logger.debug("AutoTS adapter not configured")
