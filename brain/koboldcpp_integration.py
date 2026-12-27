"""KoboldCpp integration for OKTIMAS.

KoboldCpp (unverified) [318] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LostRuins/koboldcpp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOBOLDCPP_URL',)
_KOBOLDCPP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOBOLDCPP_ENDPOINT = _val
        break
_KOBOLDCPP_AVAILABLE = bool(_KOBOLDCPP_ENDPOINT)
_KOBOLDCPP_IMPORT_ERROR = None if _KOBOLDCPP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KoboldCpp adapter"
)


_logger = logging.getLogger("oktimas.koboldcpp")


def is_koboldcpp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOBOLDCPP_AVAILABLE


def koboldcpp_memory_add(text: str, namespace: str = "koboldcpp") -> str:
    """Store a note in the OKTIMAS memory layer under the KoboldCpp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def koboldcpp_memory_search(query: str, namespace: str = "koboldcpp", k: int = 3) -> list:
    """Search OKTIMAS memory for KoboldCpp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def koboldcpp_get_info() -> dict:
    """Return KoboldCpp integration info for discovery/registry."""
    return {
        "name": "KoboldCpp",
        "repo": "https://github.com/LostRuins/koboldcpp",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOBOLDCPP_AVAILABLE,
        "load_error": _KOBOLDCPP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_koboldcpp_available",
            "koboldcpp_memory_add",
            "koboldcpp_memory_search",
        ],
    }


__all__ = [
    "is_koboldcpp_available",
    "koboldcpp_memory_add",
    "koboldcpp_memory_search",
    "koboldcpp_get_info",
]

if _KOBOLDCPP_AVAILABLE:
    _logger.info("KoboldCpp adapter configured")
else:
    _logger.debug("KoboldCpp adapter not configured")
