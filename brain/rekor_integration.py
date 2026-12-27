"""rekor integration for OKTIMAS.

rekor (unverified) [1485] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sigstore/rekor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REKOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REKOR_ENDPOINT = _val
        break
_REKOR_AVAILABLE = bool(_REKOR_ENDPOINT)
_REKOR_IMPORT_ERROR = None if _REKOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rekor adapter"
)


_logger = logging.getLogger("oktimas.rekor")


def is_rekor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REKOR_AVAILABLE


def rekor_memory_add(text: str, namespace: str = "rekor") -> str:
    """Store a note in the OKTIMAS memory layer under the rekor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rekor_memory_search(query: str, namespace: str = "rekor", k: int = 3) -> list:
    """Search OKTIMAS memory for rekor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rekor_get_info() -> dict:
    """Return rekor integration info for discovery/registry."""
    return {
        "name": "rekor",
        "repo": "https://github.com/sigstore/rekor",
        "license": "unverified",
        "kind": "adapter",
        "available": _REKOR_AVAILABLE,
        "load_error": _REKOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rekor_available",
            "rekor_memory_add",
            "rekor_memory_search",
        ],
    }


__all__ = [
    "is_rekor_available",
    "rekor_memory_add",
    "rekor_memory_search",
    "rekor_get_info",
]

if _REKOR_AVAILABLE:
    _logger.info("rekor adapter configured")
else:
    _logger.debug("rekor adapter not configured")
