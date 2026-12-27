"""parlant integration for OKTIMAS.

parlant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/emcie-co/parlant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARLANT_URL',)
_PARLANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARLANT_ENDPOINT = _val
        break
_PARLANT_AVAILABLE = bool(_PARLANT_ENDPOINT)
_PARLANT_IMPORT_ERROR = None if _PARLANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the parlant adapter"
)


_logger = logging.getLogger("oktimas.parlant")


def is_parlant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARLANT_AVAILABLE


def parlant_memory_add(text: str, namespace: str = "parlant") -> str:
    """Store a note in the OKTIMAS memory layer under the parlant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def parlant_memory_search(query: str, namespace: str = "parlant", k: int = 3) -> list:
    """Search OKTIMAS memory for parlant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def parlant_get_info() -> dict:
    """Return parlant integration info for discovery/registry."""
    return {
        "name": "parlant",
        "repo": "https://github.com/emcie-co/parlant",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARLANT_AVAILABLE,
        "load_error": _PARLANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_parlant_available",
            "parlant_memory_add",
            "parlant_memory_search",
        ],
    }


__all__ = [
    "is_parlant_available",
    "parlant_memory_add",
    "parlant_memory_search",
    "parlant_get_info",
]

if _PARLANT_AVAILABLE:
    _logger.info("parlant adapter configured")
else:
    _logger.debug("parlant adapter not configured")
