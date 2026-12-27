"""NeuTTS Air integration for OKTIMAS.

NeuTTS Air (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neuphonic/neutts-air

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEUTTS_AIR_URL',)
_NEUTTS_AIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEUTTS_AIR_ENDPOINT = _val
        break
_NEUTTS_AIR_AVAILABLE = bool(_NEUTTS_AIR_ENDPOINT)
_NEUTTS_AIR_IMPORT_ERROR = None if _NEUTTS_AIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NeuTTS Air adapter"
)


_logger = logging.getLogger("oktimas.neutts_air")


def is_neutts_air_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEUTTS_AIR_AVAILABLE


def neutts_air_memory_add(text: str, namespace: str = "neutts_air") -> str:
    """Store a note in the OKTIMAS memory layer under the NeuTTS Air namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neutts_air_memory_search(query: str, namespace: str = "neutts_air", k: int = 3) -> list:
    """Search OKTIMAS memory for NeuTTS Air notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neutts_air_get_info() -> dict:
    """Return NeuTTS Air integration info for discovery/registry."""
    return {
        "name": "NeuTTS Air",
        "repo": "https://github.com/neuphonic/neutts-air",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEUTTS_AIR_AVAILABLE,
        "load_error": _NEUTTS_AIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neutts_air_available",
            "neutts_air_memory_add",
            "neutts_air_memory_search",
        ],
    }


__all__ = [
    "is_neutts_air_available",
    "neutts_air_memory_add",
    "neutts_air_memory_search",
    "neutts_air_get_info",
]

if _NEUTTS_AIR_AVAILABLE:
    _logger.info("NeuTTS Air adapter configured")
else:
    _logger.debug("NeuTTS Air adapter not configured")
