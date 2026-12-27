"""DistServe integration for OKTIMAS.

DistServe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/llmserve/distserve

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISTSERVE_URL',)
_DISTSERVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISTSERVE_ENDPOINT = _val
        break
_DISTSERVE_AVAILABLE = bool(_DISTSERVE_ENDPOINT)
_DISTSERVE_IMPORT_ERROR = None if _DISTSERVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DistServe adapter"
)


_logger = logging.getLogger("oktimas.distserve")


def is_distserve_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISTSERVE_AVAILABLE


def distserve_memory_add(text: str, namespace: str = "distserve") -> str:
    """Store a note in the OKTIMAS memory layer under the DistServe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def distserve_memory_search(query: str, namespace: str = "distserve", k: int = 3) -> list:
    """Search OKTIMAS memory for DistServe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def distserve_get_info() -> dict:
    """Return DistServe integration info for discovery/registry."""
    return {
        "name": "DistServe",
        "repo": "https://github.com/llmserve/distserve",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISTSERVE_AVAILABLE,
        "load_error": _DISTSERVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_distserve_available",
            "distserve_memory_add",
            "distserve_memory_search",
        ],
    }


__all__ = [
    "is_distserve_available",
    "distserve_memory_add",
    "distserve_memory_search",
    "distserve_get_info",
]

if _DISTSERVE_AVAILABLE:
    _logger.info("DistServe adapter configured")
else:
    _logger.debug("DistServe adapter not configured")
