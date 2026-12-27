"""VLMEvalKit integration for OKTIMAS.

VLMEvalKit (unverified) [90] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-compass/VLMEvalKit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VLMEVALKIT_URL',)
_VLMEVALKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VLMEVALKIT_ENDPOINT = _val
        break
_VLMEVALKIT_AVAILABLE = bool(_VLMEVALKIT_ENDPOINT)
_VLMEVALKIT_IMPORT_ERROR = None if _VLMEVALKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VLMEvalKit adapter"
)


_logger = logging.getLogger("oktimas.vlmevalkit")


def is_vlmevalkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VLMEVALKIT_AVAILABLE


def vlmevalkit_memory_add(text: str, namespace: str = "vlmevalkit") -> str:
    """Store a note in the OKTIMAS memory layer under the VLMEvalKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vlmevalkit_memory_search(query: str, namespace: str = "vlmevalkit", k: int = 3) -> list:
    """Search OKTIMAS memory for VLMEvalKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vlmevalkit_get_info() -> dict:
    """Return VLMEvalKit integration info for discovery/registry."""
    return {
        "name": "VLMEvalKit",
        "repo": "https://github.com/open-compass/VLMEvalKit",
        "license": "unverified",
        "kind": "adapter",
        "available": _VLMEVALKIT_AVAILABLE,
        "load_error": _VLMEVALKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vlmevalkit_available",
            "vlmevalkit_memory_add",
            "vlmevalkit_memory_search",
        ],
    }


__all__ = [
    "is_vlmevalkit_available",
    "vlmevalkit_memory_add",
    "vlmevalkit_memory_search",
    "vlmevalkit_get_info",
]

if _VLMEVALKIT_AVAILABLE:
    _logger.info("VLMEvalKit adapter configured")
else:
    _logger.debug("VLMEvalKit adapter not configured")
