"""cmauri/eviacam integration for OKTIMAS.

cmauri/eviacam (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cmauri/eviacam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CMAURI_EVIACAM_URL',)
_CMAURI_EVIACAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CMAURI_EVIACAM_ENDPOINT = _val
        break
_CMAURI_EVIACAM_AVAILABLE = bool(_CMAURI_EVIACAM_ENDPOINT)
_CMAURI_EVIACAM_IMPORT_ERROR = None if _CMAURI_EVIACAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cmauri/eviacam adapter"
)


_logger = logging.getLogger("oktimas.cmauri_eviacam")


def is_cmauri_eviacam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CMAURI_EVIACAM_AVAILABLE


def cmauri_eviacam_memory_add(text: str, namespace: str = "cmauri_eviacam") -> str:
    """Store a note in the OKTIMAS memory layer under the cmauri/eviacam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cmauri_eviacam_memory_search(query: str, namespace: str = "cmauri_eviacam", k: int = 3) -> list:
    """Search OKTIMAS memory for cmauri/eviacam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cmauri_eviacam_get_info() -> dict:
    """Return cmauri/eviacam integration info for discovery/registry."""
    return {
        "name": "cmauri/eviacam",
        "repo": "https://github.com/cmauri/eviacam",
        "license": "unverified",
        "kind": "adapter",
        "available": _CMAURI_EVIACAM_AVAILABLE,
        "load_error": _CMAURI_EVIACAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cmauri_eviacam_available",
            "cmauri_eviacam_memory_add",
            "cmauri_eviacam_memory_search",
        ],
    }


__all__ = [
    "is_cmauri_eviacam_available",
    "cmauri_eviacam_memory_add",
    "cmauri_eviacam_memory_search",
    "cmauri_eviacam_get_info",
]

if _CMAURI_EVIACAM_AVAILABLE:
    _logger.info("cmauri/eviacam adapter configured")
else:
    _logger.debug("cmauri/eviacam adapter not configured")
