"""SebKuzminsky/pycam integration for OKTIMAS.

SebKuzminsky/pycam (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SebKuzminsky/pycam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEBKUZMINSKY_PYCAM_URL',)
_SEBKUZMINSKY_PYCAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEBKUZMINSKY_PYCAM_ENDPOINT = _val
        break
_SEBKUZMINSKY_PYCAM_AVAILABLE = bool(_SEBKUZMINSKY_PYCAM_ENDPOINT)
_SEBKUZMINSKY_PYCAM_IMPORT_ERROR = None if _SEBKUZMINSKY_PYCAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SebKuzminsky/pycam adapter"
)


_logger = logging.getLogger("oktimas.sebkuzminsky_pycam")


def is_sebkuzminsky_pycam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEBKUZMINSKY_PYCAM_AVAILABLE


def sebkuzminsky_pycam_memory_add(text: str, namespace: str = "sebkuzminsky_pycam") -> str:
    """Store a note in the OKTIMAS memory layer under the SebKuzminsky/pycam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sebkuzminsky_pycam_memory_search(query: str, namespace: str = "sebkuzminsky_pycam", k: int = 3) -> list:
    """Search OKTIMAS memory for SebKuzminsky/pycam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sebkuzminsky_pycam_get_info() -> dict:
    """Return SebKuzminsky/pycam integration info for discovery/registry."""
    return {
        "name": "SebKuzminsky/pycam",
        "repo": "https://github.com/SebKuzminsky/pycam",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEBKUZMINSKY_PYCAM_AVAILABLE,
        "load_error": _SEBKUZMINSKY_PYCAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sebkuzminsky_pycam_available",
            "sebkuzminsky_pycam_memory_add",
            "sebkuzminsky_pycam_memory_search",
        ],
    }


__all__ = [
    "is_sebkuzminsky_pycam_available",
    "sebkuzminsky_pycam_memory_add",
    "sebkuzminsky_pycam_memory_search",
    "sebkuzminsky_pycam_get_info",
]

if _SEBKUZMINSKY_PYCAM_AVAILABLE:
    _logger.info("SebKuzminsky/pycam adapter configured")
else:
    _logger.debug("SebKuzminsky/pycam adapter not configured")
