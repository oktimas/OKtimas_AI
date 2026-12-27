"""WaveFunctionCollapse integration for OKTIMAS.

WaveFunctionCollapse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mxgmn/WaveFunctionCollapse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAVEFUNCTIONCOLLAPSE_URL',)
_WAVEFUNCTIONCOLLAPSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAVEFUNCTIONCOLLAPSE_ENDPOINT = _val
        break
_WAVEFUNCTIONCOLLAPSE_AVAILABLE = bool(_WAVEFUNCTIONCOLLAPSE_ENDPOINT)
_WAVEFUNCTIONCOLLAPSE_IMPORT_ERROR = None if _WAVEFUNCTIONCOLLAPSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WaveFunctionCollapse adapter"
)


_logger = logging.getLogger("oktimas.wavefunctioncollapse")


def is_wavefunctioncollapse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAVEFUNCTIONCOLLAPSE_AVAILABLE


def wavefunctioncollapse_memory_add(text: str, namespace: str = "wavefunctioncollapse") -> str:
    """Store a note in the OKTIMAS memory layer under the WaveFunctionCollapse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wavefunctioncollapse_memory_search(query: str, namespace: str = "wavefunctioncollapse", k: int = 3) -> list:
    """Search OKTIMAS memory for WaveFunctionCollapse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wavefunctioncollapse_get_info() -> dict:
    """Return WaveFunctionCollapse integration info for discovery/registry."""
    return {
        "name": "WaveFunctionCollapse",
        "repo": "https://github.com/mxgmn/WaveFunctionCollapse",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAVEFUNCTIONCOLLAPSE_AVAILABLE,
        "load_error": _WAVEFUNCTIONCOLLAPSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wavefunctioncollapse_available",
            "wavefunctioncollapse_memory_add",
            "wavefunctioncollapse_memory_search",
        ],
    }


__all__ = [
    "is_wavefunctioncollapse_available",
    "wavefunctioncollapse_memory_add",
    "wavefunctioncollapse_memory_search",
    "wavefunctioncollapse_get_info",
]

if _WAVEFUNCTIONCOLLAPSE_AVAILABLE:
    _logger.info("WaveFunctionCollapse adapter configured")
else:
    _logger.debug("WaveFunctionCollapse adapter not configured")
