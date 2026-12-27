"""AirSim integration for OKTIMAS.

AirSim (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/airsim

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_AIRSIM_URL',)
_MICROSOFT_AIRSIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_AIRSIM_ENDPOINT = _val
        break
_MICROSOFT_AIRSIM_AVAILABLE = bool(_MICROSOFT_AIRSIM_ENDPOINT)
_MICROSOFT_AIRSIM_IMPORT_ERROR = None if _MICROSOFT_AIRSIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AirSim adapter"
)


_logger = logging.getLogger("oktimas.microsoft_airsim")


def is_microsoft_airsim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_AIRSIM_AVAILABLE


def microsoft_airsim_memory_add(text: str, namespace: str = "microsoft_airsim") -> str:
    """Store a note in the OKTIMAS memory layer under the AirSim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_airsim_memory_search(query: str, namespace: str = "microsoft_airsim", k: int = 3) -> list:
    """Search OKTIMAS memory for AirSim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_airsim_get_info() -> dict:
    """Return AirSim integration info for discovery/registry."""
    return {
        "name": "AirSim",
        "repo": "https://github.com/microsoft/airsim",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _MICROSOFT_AIRSIM_AVAILABLE,
        "load_error": _MICROSOFT_AIRSIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_airsim_available",
            "microsoft_airsim_memory_add",
            "microsoft_airsim_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_airsim_available",
    "microsoft_airsim_memory_add",
    "microsoft_airsim_memory_search",
    "microsoft_airsim_get_info",
]

if _MICROSOFT_AIRSIM_AVAILABLE:
    _logger.info("AirSim adapter configured")
else:
    _logger.debug("AirSim adapter not configured")
