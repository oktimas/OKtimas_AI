"""astron-rpa integration for OKTIMAS.

astron-rpa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iflytek/astron-rpa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASTRON_RPA_URL',)
_ASTRON_RPA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRON_RPA_ENDPOINT = _val
        break
_ASTRON_RPA_AVAILABLE = bool(_ASTRON_RPA_ENDPOINT)
_ASTRON_RPA_IMPORT_ERROR = None if _ASTRON_RPA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the astron-rpa adapter"
)


_logger = logging.getLogger("oktimas.astron_rpa")


def is_astron_rpa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRON_RPA_AVAILABLE


def astron_rpa_memory_add(text: str, namespace: str = "astron_rpa") -> str:
    """Store a note in the OKTIMAS memory layer under the astron-rpa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astron_rpa_memory_search(query: str, namespace: str = "astron_rpa", k: int = 3) -> list:
    """Search OKTIMAS memory for astron-rpa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astron_rpa_get_info() -> dict:
    """Return astron-rpa integration info for discovery/registry."""
    return {
        "name": "astron-rpa",
        "repo": "https://github.com/iflytek/astron-rpa",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASTRON_RPA_AVAILABLE,
        "load_error": _ASTRON_RPA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astron_rpa_available",
            "astron_rpa_memory_add",
            "astron_rpa_memory_search",
        ],
    }


__all__ = [
    "is_astron_rpa_available",
    "astron_rpa_memory_add",
    "astron_rpa_memory_search",
    "astron_rpa_get_info",
]

if _ASTRON_RPA_AVAILABLE:
    _logger.info("astron-rpa adapter configured")
else:
    _logger.debug("astron-rpa adapter not configured")
