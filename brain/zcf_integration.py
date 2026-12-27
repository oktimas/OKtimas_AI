"""zcf integration for OKTIMAS.

zcf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ufomiao/zcf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZCF_URL',)
_ZCF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZCF_ENDPOINT = _val
        break
_ZCF_AVAILABLE = bool(_ZCF_ENDPOINT)
_ZCF_IMPORT_ERROR = None if _ZCF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zcf adapter"
)


_logger = logging.getLogger("oktimas.zcf")


def is_zcf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZCF_AVAILABLE


def zcf_memory_add(text: str, namespace: str = "zcf") -> str:
    """Store a note in the OKTIMAS memory layer under the zcf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zcf_memory_search(query: str, namespace: str = "zcf", k: int = 3) -> list:
    """Search OKTIMAS memory for zcf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zcf_get_info() -> dict:
    """Return zcf integration info for discovery/registry."""
    return {
        "name": "zcf",
        "repo": "https://github.com/ufomiao/zcf",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZCF_AVAILABLE,
        "load_error": _ZCF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zcf_available",
            "zcf_memory_add",
            "zcf_memory_search",
        ],
    }


__all__ = [
    "is_zcf_available",
    "zcf_memory_add",
    "zcf_memory_search",
    "zcf_get_info",
]

if _ZCF_AVAILABLE:
    _logger.info("zcf adapter configured")
else:
    _logger.debug("zcf adapter not configured")
