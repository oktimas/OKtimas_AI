"""DedalusProject/dedalus integration for OKTIMAS.

DedalusProject/dedalus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DedalusProject/dedalus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEDALUSPROJECT_DEDALUS_URL',)
_DEDALUSPROJECT_DEDALUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEDALUSPROJECT_DEDALUS_ENDPOINT = _val
        break
_DEDALUSPROJECT_DEDALUS_AVAILABLE = bool(_DEDALUSPROJECT_DEDALUS_ENDPOINT)
_DEDALUSPROJECT_DEDALUS_IMPORT_ERROR = None if _DEDALUSPROJECT_DEDALUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DedalusProject/dedalus adapter"
)


_logger = logging.getLogger("oktimas.dedalusproject_dedalus")


def is_dedalusproject_dedalus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEDALUSPROJECT_DEDALUS_AVAILABLE


def dedalusproject_dedalus_memory_add(text: str, namespace: str = "dedalusproject_dedalus") -> str:
    """Store a note in the OKTIMAS memory layer under the DedalusProject/dedalus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dedalusproject_dedalus_memory_search(query: str, namespace: str = "dedalusproject_dedalus", k: int = 3) -> list:
    """Search OKTIMAS memory for DedalusProject/dedalus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dedalusproject_dedalus_get_info() -> dict:
    """Return DedalusProject/dedalus integration info for discovery/registry."""
    return {
        "name": "DedalusProject/dedalus",
        "repo": "https://github.com/DedalusProject/dedalus",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEDALUSPROJECT_DEDALUS_AVAILABLE,
        "load_error": _DEDALUSPROJECT_DEDALUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dedalusproject_dedalus_available",
            "dedalusproject_dedalus_memory_add",
            "dedalusproject_dedalus_memory_search",
        ],
    }


__all__ = [
    "is_dedalusproject_dedalus_available",
    "dedalusproject_dedalus_memory_add",
    "dedalusproject_dedalus_memory_search",
    "dedalusproject_dedalus_get_info",
]

if _DEDALUSPROJECT_DEDALUS_AVAILABLE:
    _logger.info("DedalusProject/dedalus adapter configured")
else:
    _logger.debug("DedalusProject/dedalus adapter not configured")
