"""CoffeaTeam/coffea integration for OKTIMAS.

CoffeaTeam/coffea (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CoffeaTeam/coffea

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COFFEATEAM_COFFEA_URL',)
_COFFEATEAM_COFFEA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COFFEATEAM_COFFEA_ENDPOINT = _val
        break
_COFFEATEAM_COFFEA_AVAILABLE = bool(_COFFEATEAM_COFFEA_ENDPOINT)
_COFFEATEAM_COFFEA_IMPORT_ERROR = None if _COFFEATEAM_COFFEA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CoffeaTeam/coffea adapter"
)


_logger = logging.getLogger("oktimas.coffeateam_coffea")


def is_coffeateam_coffea_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COFFEATEAM_COFFEA_AVAILABLE


def coffeateam_coffea_memory_add(text: str, namespace: str = "coffeateam_coffea") -> str:
    """Store a note in the OKTIMAS memory layer under the CoffeaTeam/coffea namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coffeateam_coffea_memory_search(query: str, namespace: str = "coffeateam_coffea", k: int = 3) -> list:
    """Search OKTIMAS memory for CoffeaTeam/coffea notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coffeateam_coffea_get_info() -> dict:
    """Return CoffeaTeam/coffea integration info for discovery/registry."""
    return {
        "name": "CoffeaTeam/coffea",
        "repo": "https://github.com/CoffeaTeam/coffea",
        "license": "unverified",
        "kind": "adapter",
        "available": _COFFEATEAM_COFFEA_AVAILABLE,
        "load_error": _COFFEATEAM_COFFEA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coffeateam_coffea_available",
            "coffeateam_coffea_memory_add",
            "coffeateam_coffea_memory_search",
        ],
    }


__all__ = [
    "is_coffeateam_coffea_available",
    "coffeateam_coffea_memory_add",
    "coffeateam_coffea_memory_search",
    "coffeateam_coffea_get_info",
]

if _COFFEATEAM_COFFEA_AVAILABLE:
    _logger.info("CoffeaTeam/coffea adapter configured")
else:
    _logger.debug("CoffeaTeam/coffea adapter not configured")
