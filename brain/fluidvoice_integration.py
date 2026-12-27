"""FluidVoice integration for OKTIMAS.

FluidVoice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/altic-dev/FluidVoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLUIDVOICE_URL',)
_FLUIDVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUIDVOICE_ENDPOINT = _val
        break
_FLUIDVOICE_AVAILABLE = bool(_FLUIDVOICE_ENDPOINT)
_FLUIDVOICE_IMPORT_ERROR = None if _FLUIDVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FluidVoice adapter"
)


_logger = logging.getLogger("oktimas.fluidvoice")


def is_fluidvoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUIDVOICE_AVAILABLE


def fluidvoice_memory_add(text: str, namespace: str = "fluidvoice") -> str:
    """Store a note in the OKTIMAS memory layer under the FluidVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fluidvoice_memory_search(query: str, namespace: str = "fluidvoice", k: int = 3) -> list:
    """Search OKTIMAS memory for FluidVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fluidvoice_get_info() -> dict:
    """Return FluidVoice integration info for discovery/registry."""
    return {
        "name": "FluidVoice",
        "repo": "https://github.com/altic-dev/FluidVoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUIDVOICE_AVAILABLE,
        "load_error": _FLUIDVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fluidvoice_available",
            "fluidvoice_memory_add",
            "fluidvoice_memory_search",
        ],
    }


__all__ = [
    "is_fluidvoice_available",
    "fluidvoice_memory_add",
    "fluidvoice_memory_search",
    "fluidvoice_get_info",
]

if _FLUIDVOICE_AVAILABLE:
    _logger.info("FluidVoice adapter configured")
else:
    _logger.debug("FluidVoice adapter not configured")
