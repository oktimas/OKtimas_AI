"""rig integration for OKTIMAS.

rig (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/0xplaygrounds/rig

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_0XPLAYGROUNDS_RIG_URL',)
_R_0XPLAYGROUNDS_RIG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_0XPLAYGROUNDS_RIG_ENDPOINT = _val
        break
_R_0XPLAYGROUNDS_RIG_AVAILABLE = bool(_R_0XPLAYGROUNDS_RIG_ENDPOINT)
_R_0XPLAYGROUNDS_RIG_IMPORT_ERROR = None if _R_0XPLAYGROUNDS_RIG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rig adapter"
)


_logger = logging.getLogger("oktimas.r_0xplaygrounds_rig")


def is_r_0xplaygrounds_rig_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_0XPLAYGROUNDS_RIG_AVAILABLE


def r_0xplaygrounds_rig_memory_add(text: str, namespace: str = "r_0xplaygrounds_rig") -> str:
    """Store a note in the OKTIMAS memory layer under the rig namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_0xplaygrounds_rig_memory_search(query: str, namespace: str = "r_0xplaygrounds_rig", k: int = 3) -> list:
    """Search OKTIMAS memory for rig notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_0xplaygrounds_rig_get_info() -> dict:
    """Return rig integration info for discovery/registry."""
    return {
        "name": "rig",
        "repo": "https://github.com/0xplaygrounds/rig",
        "license": "MIT",
        "kind": "adapter",
        "available": _R_0XPLAYGROUNDS_RIG_AVAILABLE,
        "load_error": _R_0XPLAYGROUNDS_RIG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_0xplaygrounds_rig_available",
            "r_0xplaygrounds_rig_memory_add",
            "r_0xplaygrounds_rig_memory_search",
        ],
    }


__all__ = [
    "is_r_0xplaygrounds_rig_available",
    "r_0xplaygrounds_rig_memory_add",
    "r_0xplaygrounds_rig_memory_search",
    "r_0xplaygrounds_rig_get_info",
]

if _R_0XPLAYGROUNDS_RIG_AVAILABLE:
    _logger.info("rig adapter configured")
else:
    _logger.debug("rig adapter not configured")
