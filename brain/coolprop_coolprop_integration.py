"""CoolProp/CoolProp integration for OKTIMAS.

CoolProp/CoolProp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CoolProp/CoolProp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COOLPROP_COOLPROP_URL',)
_COOLPROP_COOLPROP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COOLPROP_COOLPROP_ENDPOINT = _val
        break
_COOLPROP_COOLPROP_AVAILABLE = bool(_COOLPROP_COOLPROP_ENDPOINT)
_COOLPROP_COOLPROP_IMPORT_ERROR = None if _COOLPROP_COOLPROP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CoolProp/CoolProp adapter"
)


_logger = logging.getLogger("oktimas.coolprop_coolprop")


def is_coolprop_coolprop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COOLPROP_COOLPROP_AVAILABLE


def coolprop_coolprop_memory_add(text: str, namespace: str = "coolprop_coolprop") -> str:
    """Store a note in the OKTIMAS memory layer under the CoolProp/CoolProp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coolprop_coolprop_memory_search(query: str, namespace: str = "coolprop_coolprop", k: int = 3) -> list:
    """Search OKTIMAS memory for CoolProp/CoolProp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coolprop_coolprop_get_info() -> dict:
    """Return CoolProp/CoolProp integration info for discovery/registry."""
    return {
        "name": "CoolProp/CoolProp",
        "repo": "https://github.com/CoolProp/CoolProp",
        "license": "unverified",
        "kind": "adapter",
        "available": _COOLPROP_COOLPROP_AVAILABLE,
        "load_error": _COOLPROP_COOLPROP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coolprop_coolprop_available",
            "coolprop_coolprop_memory_add",
            "coolprop_coolprop_memory_search",
        ],
    }


__all__ = [
    "is_coolprop_coolprop_available",
    "coolprop_coolprop_memory_add",
    "coolprop_coolprop_memory_search",
    "coolprop_coolprop_get_info",
]

if _COOLPROP_COOLPROP_AVAILABLE:
    _logger.info("CoolProp/CoolProp adapter configured")
else:
    _logger.debug("CoolProp/CoolProp adapter not configured")
