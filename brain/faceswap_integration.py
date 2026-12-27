"""faceswap integration for OKTIMAS.

faceswap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepfakes/faceswap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FACESWAP_URL',)
_FACESWAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FACESWAP_ENDPOINT = _val
        break
_FACESWAP_AVAILABLE = bool(_FACESWAP_ENDPOINT)
_FACESWAP_IMPORT_ERROR = None if _FACESWAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the faceswap adapter"
)


_logger = logging.getLogger("oktimas.faceswap")


def is_faceswap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FACESWAP_AVAILABLE


def faceswap_memory_add(text: str, namespace: str = "faceswap") -> str:
    """Store a note in the OKTIMAS memory layer under the faceswap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def faceswap_memory_search(query: str, namespace: str = "faceswap", k: int = 3) -> list:
    """Search OKTIMAS memory for faceswap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def faceswap_get_info() -> dict:
    """Return faceswap integration info for discovery/registry."""
    return {
        "name": "faceswap",
        "repo": "https://github.com/deepfakes/faceswap",
        "license": "unverified",
        "kind": "adapter",
        "available": _FACESWAP_AVAILABLE,
        "load_error": _FACESWAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_faceswap_available",
            "faceswap_memory_add",
            "faceswap_memory_search",
        ],
    }


__all__ = [
    "is_faceswap_available",
    "faceswap_memory_add",
    "faceswap_memory_search",
    "faceswap_get_info",
]

if _FACESWAP_AVAILABLE:
    _logger.info("faceswap adapter configured")
else:
    _logger.debug("faceswap adapter not configured")
