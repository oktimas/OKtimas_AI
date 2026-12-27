"""emilianavt/OpenSeeFace integration for OKTIMAS.

emilianavt/OpenSeeFace (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/emilianavt/OpenSeeFace

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EMILIANAVT_OPENSEEFACE_URL',)
_EMILIANAVT_OPENSEEFACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EMILIANAVT_OPENSEEFACE_ENDPOINT = _val
        break
_EMILIANAVT_OPENSEEFACE_AVAILABLE = bool(_EMILIANAVT_OPENSEEFACE_ENDPOINT)
_EMILIANAVT_OPENSEEFACE_IMPORT_ERROR = None if _EMILIANAVT_OPENSEEFACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the emilianavt/OpenSeeFace adapter"
)


_logger = logging.getLogger("oktimas.emilianavt_openseeface")


def is_emilianavt_openseeface_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EMILIANAVT_OPENSEEFACE_AVAILABLE


def emilianavt_openseeface_memory_add(text: str, namespace: str = "emilianavt_openseeface") -> str:
    """Store a note in the OKTIMAS memory layer under the emilianavt/OpenSeeFace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def emilianavt_openseeface_memory_search(query: str, namespace: str = "emilianavt_openseeface", k: int = 3) -> list:
    """Search OKTIMAS memory for emilianavt/OpenSeeFace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def emilianavt_openseeface_get_info() -> dict:
    """Return emilianavt/OpenSeeFace integration info for discovery/registry."""
    return {
        "name": "emilianavt/OpenSeeFace",
        "repo": "https://github.com/emilianavt/OpenSeeFace",
        "license": "unverified",
        "kind": "adapter",
        "available": _EMILIANAVT_OPENSEEFACE_AVAILABLE,
        "load_error": _EMILIANAVT_OPENSEEFACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_emilianavt_openseeface_available",
            "emilianavt_openseeface_memory_add",
            "emilianavt_openseeface_memory_search",
        ],
    }


__all__ = [
    "is_emilianavt_openseeface_available",
    "emilianavt_openseeface_memory_add",
    "emilianavt_openseeface_memory_search",
    "emilianavt_openseeface_get_info",
]

if _EMILIANAVT_OPENSEEFACE_AVAILABLE:
    _logger.info("emilianavt/OpenSeeFace adapter configured")
else:
    _logger.debug("emilianavt/OpenSeeFace adapter not configured")
