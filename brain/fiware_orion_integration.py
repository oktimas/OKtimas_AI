"""FIWARE Orion integration for OKTIMAS.

FIWARE Orion (unverified) [804] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/telefonicaid/fiware-orion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FIWARE_ORION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIWARE_ORION_ENDPOINT = _val
        break
_FIWARE_ORION_AVAILABLE = bool(_FIWARE_ORION_ENDPOINT)
_FIWARE_ORION_IMPORT_ERROR = None if _FIWARE_ORION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FIWARE Orion adapter"
)


_logger = logging.getLogger("oktimas.fiware_orion")


def is_fiware_orion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIWARE_ORION_AVAILABLE


def fiware_orion_memory_add(text: str, namespace: str = "fiware_orion") -> str:
    """Store a note in the OKTIMAS memory layer under the FIWARE Orion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fiware_orion_memory_search(query: str, namespace: str = "fiware_orion", k: int = 3) -> list:
    """Search OKTIMAS memory for FIWARE Orion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fiware_orion_get_info() -> dict:
    """Return FIWARE Orion integration info for discovery/registry."""
    return {
        "name": "FIWARE Orion",
        "repo": "https://github.com/telefonicaid/fiware-orion",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIWARE_ORION_AVAILABLE,
        "load_error": _FIWARE_ORION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fiware_orion_available",
            "fiware_orion_memory_add",
            "fiware_orion_memory_search",
        ],
    }


__all__ = [
    "is_fiware_orion_available",
    "fiware_orion_memory_add",
    "fiware_orion_memory_search",
    "fiware_orion_get_info",
]

if _FIWARE_ORION_AVAILABLE:
    _logger.info("FIWARE Orion adapter configured")
else:
    _logger.debug("FIWARE Orion adapter not configured")
