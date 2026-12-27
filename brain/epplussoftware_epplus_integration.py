"""EPPlusSoftware/EPPlus integration for OKTIMAS.

EPPlusSoftware/EPPlus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EPPlusSoftware/EPPlus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EPPLUSSOFTWARE_EPPLUS_URL',)
_EPPLUSSOFTWARE_EPPLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EPPLUSSOFTWARE_EPPLUS_ENDPOINT = _val
        break
_EPPLUSSOFTWARE_EPPLUS_AVAILABLE = bool(_EPPLUSSOFTWARE_EPPLUS_ENDPOINT)
_EPPLUSSOFTWARE_EPPLUS_IMPORT_ERROR = None if _EPPLUSSOFTWARE_EPPLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EPPlusSoftware/EPPlus adapter"
)


_logger = logging.getLogger("oktimas.epplussoftware_epplus")


def is_epplussoftware_epplus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EPPLUSSOFTWARE_EPPLUS_AVAILABLE


def epplussoftware_epplus_memory_add(text: str, namespace: str = "epplussoftware_epplus") -> str:
    """Store a note in the OKTIMAS memory layer under the EPPlusSoftware/EPPlus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def epplussoftware_epplus_memory_search(query: str, namespace: str = "epplussoftware_epplus", k: int = 3) -> list:
    """Search OKTIMAS memory for EPPlusSoftware/EPPlus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def epplussoftware_epplus_get_info() -> dict:
    """Return EPPlusSoftware/EPPlus integration info for discovery/registry."""
    return {
        "name": "EPPlusSoftware/EPPlus",
        "repo": "https://github.com/EPPlusSoftware/EPPlus",
        "license": "unverified",
        "kind": "adapter",
        "available": _EPPLUSSOFTWARE_EPPLUS_AVAILABLE,
        "load_error": _EPPLUSSOFTWARE_EPPLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_epplussoftware_epplus_available",
            "epplussoftware_epplus_memory_add",
            "epplussoftware_epplus_memory_search",
        ],
    }


__all__ = [
    "is_epplussoftware_epplus_available",
    "epplussoftware_epplus_memory_add",
    "epplussoftware_epplus_memory_search",
    "epplussoftware_epplus_get_info",
]

if _EPPLUSSOFTWARE_EPPLUS_AVAILABLE:
    _logger.info("EPPlusSoftware/EPPlus adapter configured")
else:
    _logger.debug("EPPlusSoftware/EPPlus adapter not configured")
