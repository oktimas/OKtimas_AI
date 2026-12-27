"""OpenSim integration for OKTIMAS.

OpenSim (unverified) [945] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensim-org/opensim-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSIM_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSIM_CORE_ENDPOINT = _val
        break
_OPENSIM_CORE_AVAILABLE = bool(_OPENSIM_CORE_ENDPOINT)
_OPENSIM_CORE_IMPORT_ERROR = None if _OPENSIM_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSim adapter"
)


_logger = logging.getLogger("oktimas.opensim_core")


def is_opensim_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSIM_CORE_AVAILABLE


def opensim_core_memory_add(text: str, namespace: str = "opensim_core") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensim_core_memory_search(query: str, namespace: str = "opensim_core", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensim_core_get_info() -> dict:
    """Return OpenSim integration info for discovery/registry."""
    return {
        "name": "OpenSim",
        "repo": "https://github.com/opensim-org/opensim-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSIM_CORE_AVAILABLE,
        "load_error": _OPENSIM_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensim_core_available",
            "opensim_core_memory_add",
            "opensim_core_memory_search",
        ],
    }


__all__ = [
    "is_opensim_core_available",
    "opensim_core_memory_add",
    "opensim_core_memory_search",
    "opensim_core_get_info",
]

if _OPENSIM_CORE_AVAILABLE:
    _logger.info("OpenSim adapter configured")
else:
    _logger.debug("OpenSim adapter not configured")
