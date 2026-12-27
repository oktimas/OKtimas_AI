"""ElegantRL integration for OKTIMAS.

ElegantRL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ai4finance-foundation/elegantrl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELEGANTRL_URL',)
_ELEGANTRL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELEGANTRL_ENDPOINT = _val
        break
_ELEGANTRL_AVAILABLE = bool(_ELEGANTRL_ENDPOINT)
_ELEGANTRL_IMPORT_ERROR = None if _ELEGANTRL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ElegantRL adapter"
)


_logger = logging.getLogger("oktimas.elegantrl")


def is_elegantrl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELEGANTRL_AVAILABLE


def elegantrl_memory_add(text: str, namespace: str = "elegantrl") -> str:
    """Store a note in the OKTIMAS memory layer under the ElegantRL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elegantrl_memory_search(query: str, namespace: str = "elegantrl", k: int = 3) -> list:
    """Search OKTIMAS memory for ElegantRL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elegantrl_get_info() -> dict:
    """Return ElegantRL integration info for discovery/registry."""
    return {
        "name": "ElegantRL",
        "repo": "https://github.com/ai4finance-foundation/elegantrl",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELEGANTRL_AVAILABLE,
        "load_error": _ELEGANTRL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elegantrl_available",
            "elegantrl_memory_add",
            "elegantrl_memory_search",
        ],
    }


__all__ = [
    "is_elegantrl_available",
    "elegantrl_memory_add",
    "elegantrl_memory_search",
    "elegantrl_get_info",
]

if _ELEGANTRL_AVAILABLE:
    _logger.info("ElegantRL adapter configured")
else:
    _logger.debug("ElegantRL adapter not configured")
