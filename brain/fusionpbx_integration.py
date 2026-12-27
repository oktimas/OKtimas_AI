"""FusionPBX integration for OKTIMAS.

FusionPBX (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fusionpbx/fusionpbx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FUSIONPBX_URL',)
_FUSIONPBX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FUSIONPBX_ENDPOINT = _val
        break
_FUSIONPBX_AVAILABLE = bool(_FUSIONPBX_ENDPOINT)
_FUSIONPBX_IMPORT_ERROR = None if _FUSIONPBX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FusionPBX adapter"
)


_logger = logging.getLogger("oktimas.fusionpbx")


def is_fusionpbx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FUSIONPBX_AVAILABLE


def fusionpbx_memory_add(text: str, namespace: str = "fusionpbx") -> str:
    """Store a note in the OKTIMAS memory layer under the FusionPBX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fusionpbx_memory_search(query: str, namespace: str = "fusionpbx", k: int = 3) -> list:
    """Search OKTIMAS memory for FusionPBX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fusionpbx_get_info() -> dict:
    """Return FusionPBX integration info for discovery/registry."""
    return {
        "name": "FusionPBX",
        "repo": "https://github.com/fusionpbx/fusionpbx",
        "license": "unverified",
        "kind": "adapter",
        "available": _FUSIONPBX_AVAILABLE,
        "load_error": _FUSIONPBX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fusionpbx_available",
            "fusionpbx_memory_add",
            "fusionpbx_memory_search",
        ],
    }


__all__ = [
    "is_fusionpbx_available",
    "fusionpbx_memory_add",
    "fusionpbx_memory_search",
    "fusionpbx_get_info",
]

if _FUSIONPBX_AVAILABLE:
    _logger.info("FusionPBX adapter configured")
else:
    _logger.debug("FusionPBX adapter not configured")
