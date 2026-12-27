"""CraniMem integration for OKTIMAS.

CraniMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pearlmody05/cranimem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CRANIMEM_URL',)
_CRANIMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CRANIMEM_ENDPOINT = _val
        break
_CRANIMEM_AVAILABLE = bool(_CRANIMEM_ENDPOINT)
_CRANIMEM_IMPORT_ERROR = None if _CRANIMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CraniMem adapter"
)


_logger = logging.getLogger("oktimas.cranimem")


def is_cranimem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CRANIMEM_AVAILABLE


def cranimem_memory_add(text: str, namespace: str = "cranimem") -> str:
    """Store a note in the OKTIMAS memory layer under the CraniMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cranimem_memory_search(query: str, namespace: str = "cranimem", k: int = 3) -> list:
    """Search OKTIMAS memory for CraniMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cranimem_get_info() -> dict:
    """Return CraniMem integration info for discovery/registry."""
    return {
        "name": "CraniMem",
        "repo": "https://github.com/pearlmody05/cranimem",
        "license": "unverified",
        "kind": "adapter",
        "available": _CRANIMEM_AVAILABLE,
        "load_error": _CRANIMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cranimem_available",
            "cranimem_memory_add",
            "cranimem_memory_search",
        ],
    }


__all__ = [
    "is_cranimem_available",
    "cranimem_memory_add",
    "cranimem_memory_search",
    "cranimem_get_info",
]

if _CRANIMEM_AVAILABLE:
    _logger.info("CraniMem adapter configured")
else:
    _logger.debug("CraniMem adapter not configured")
