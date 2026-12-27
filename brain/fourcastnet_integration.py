"""FourCastNet integration for OKTIMAS.

FourCastNet (unverified) [841] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVlabs/FourCastNet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FOURCASTNET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOURCASTNET_ENDPOINT = _val
        break
_FOURCASTNET_AVAILABLE = bool(_FOURCASTNET_ENDPOINT)
_FOURCASTNET_IMPORT_ERROR = None if _FOURCASTNET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FourCastNet adapter"
)


_logger = logging.getLogger("oktimas.fourcastnet")


def is_fourcastnet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOURCASTNET_AVAILABLE


def fourcastnet_memory_add(text: str, namespace: str = "fourcastnet") -> str:
    """Store a note in the OKTIMAS memory layer under the FourCastNet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fourcastnet_memory_search(query: str, namespace: str = "fourcastnet", k: int = 3) -> list:
    """Search OKTIMAS memory for FourCastNet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fourcastnet_get_info() -> dict:
    """Return FourCastNet integration info for discovery/registry."""
    return {
        "name": "FourCastNet",
        "repo": "https://github.com/NVlabs/FourCastNet",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOURCASTNET_AVAILABLE,
        "load_error": _FOURCASTNET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fourcastnet_available",
            "fourcastnet_memory_add",
            "fourcastnet_memory_search",
        ],
    }


__all__ = [
    "is_fourcastnet_available",
    "fourcastnet_memory_add",
    "fourcastnet_memory_search",
    "fourcastnet_get_info",
]

if _FOURCASTNET_AVAILABLE:
    _logger.info("FourCastNet adapter configured")
else:
    _logger.debug("FourCastNet adapter not configured")
