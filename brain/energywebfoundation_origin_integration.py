"""energywebfoundation/origin integration for OKTIMAS.

energywebfoundation/origin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/energywebfoundation/origin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENERGYWEBFOUNDATION_ORIGIN_URL',)
_ENERGYWEBFOUNDATION_ORIGIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENERGYWEBFOUNDATION_ORIGIN_ENDPOINT = _val
        break
_ENERGYWEBFOUNDATION_ORIGIN_AVAILABLE = bool(_ENERGYWEBFOUNDATION_ORIGIN_ENDPOINT)
_ENERGYWEBFOUNDATION_ORIGIN_IMPORT_ERROR = None if _ENERGYWEBFOUNDATION_ORIGIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the energywebfoundation/origin adapter"
)


_logger = logging.getLogger("oktimas.energywebfoundation_origin")


def is_energywebfoundation_origin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENERGYWEBFOUNDATION_ORIGIN_AVAILABLE


def energywebfoundation_origin_memory_add(text: str, namespace: str = "energywebfoundation_origin") -> str:
    """Store a note in the OKTIMAS memory layer under the energywebfoundation/origin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def energywebfoundation_origin_memory_search(query: str, namespace: str = "energywebfoundation_origin", k: int = 3) -> list:
    """Search OKTIMAS memory for energywebfoundation/origin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def energywebfoundation_origin_get_info() -> dict:
    """Return energywebfoundation/origin integration info for discovery/registry."""
    return {
        "name": "energywebfoundation/origin",
        "repo": "https://github.com/energywebfoundation/origin",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENERGYWEBFOUNDATION_ORIGIN_AVAILABLE,
        "load_error": _ENERGYWEBFOUNDATION_ORIGIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_energywebfoundation_origin_available",
            "energywebfoundation_origin_memory_add",
            "energywebfoundation_origin_memory_search",
        ],
    }


__all__ = [
    "is_energywebfoundation_origin_available",
    "energywebfoundation_origin_memory_add",
    "energywebfoundation_origin_memory_search",
    "energywebfoundation_origin_get_info",
]

if _ENERGYWEBFOUNDATION_ORIGIN_AVAILABLE:
    _logger.info("energywebfoundation/origin adapter configured")
else:
    _logger.debug("energywebfoundation/origin adapter not configured")
