"""DVWA integration for OKTIMAS.

DVWA (license GPL-3.0) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/digininja/DVWA

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DVWA_URL',)
_DVWA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DVWA_ENDPOINT = _val
        break
_DVWA_AVAILABLE = bool(_DVWA_ENDPOINT)
_DVWA_IMPORT_ERROR = None if _DVWA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DVWA adapter"
)


_logger = logging.getLogger("oktimas.dvwa")


def is_dvwa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DVWA_AVAILABLE


def dvwa_memory_add(text: str, namespace: str = "dvwa") -> str:
    """Store a note in the OKTIMAS memory layer under the DVWA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dvwa_memory_search(query: str, namespace: str = "dvwa", k: int = 3) -> list:
    """Search OKTIMAS memory for DVWA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dvwa_get_info() -> dict:
    """Return DVWA integration info for discovery/registry."""
    return {
        "name": "DVWA",
        "repo": "https://github.com/digininja/DVWA",
        "license": "unverified",
        "kind": "adapter",
        "available": _DVWA_AVAILABLE,
        "load_error": _DVWA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dvwa_available",
            "dvwa_memory_add",
            "dvwa_memory_search",
        ],
    }


__all__ = [
    "is_dvwa_available",
    "dvwa_memory_add",
    "dvwa_memory_search",
    "dvwa_get_info",
]

if _DVWA_AVAILABLE:
    _logger.info("DVWA adapter configured")
else:
    _logger.debug("DVWA adapter not configured")
