"""icehrm/icehrm integration for OKTIMAS.

icehrm/icehrm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/icehrm/icehrm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ICEHRM_ICEHRM_URL',)
_ICEHRM_ICEHRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICEHRM_ICEHRM_ENDPOINT = _val
        break
_ICEHRM_ICEHRM_AVAILABLE = bool(_ICEHRM_ICEHRM_ENDPOINT)
_ICEHRM_ICEHRM_IMPORT_ERROR = None if _ICEHRM_ICEHRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the icehrm/icehrm adapter"
)


_logger = logging.getLogger("oktimas.icehrm_icehrm")


def is_icehrm_icehrm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICEHRM_ICEHRM_AVAILABLE


def icehrm_icehrm_memory_add(text: str, namespace: str = "icehrm_icehrm") -> str:
    """Store a note in the OKTIMAS memory layer under the icehrm/icehrm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def icehrm_icehrm_memory_search(query: str, namespace: str = "icehrm_icehrm", k: int = 3) -> list:
    """Search OKTIMAS memory for icehrm/icehrm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def icehrm_icehrm_get_info() -> dict:
    """Return icehrm/icehrm integration info for discovery/registry."""
    return {
        "name": "icehrm/icehrm",
        "repo": "https://github.com/icehrm/icehrm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICEHRM_ICEHRM_AVAILABLE,
        "load_error": _ICEHRM_ICEHRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_icehrm_icehrm_available",
            "icehrm_icehrm_memory_add",
            "icehrm_icehrm_memory_search",
        ],
    }


__all__ = [
    "is_icehrm_icehrm_available",
    "icehrm_icehrm_memory_add",
    "icehrm_icehrm_memory_search",
    "icehrm_icehrm_get_info",
]

if _ICEHRM_ICEHRM_AVAILABLE:
    _logger.info("icehrm/icehrm adapter configured")
else:
    _logger.debug("icehrm/icehrm adapter not configured")
