"""DUSt3R integration for OKTIMAS.

DUSt3R (unverified) [149] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/naver/dust3r

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DUST3R_URL',)
_DUST3R_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DUST3R_ENDPOINT = _val
        break
_DUST3R_AVAILABLE = bool(_DUST3R_ENDPOINT)
_DUST3R_IMPORT_ERROR = None if _DUST3R_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DUSt3R adapter"
)


_logger = logging.getLogger("oktimas.dust3r")


def is_dust3r_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DUST3R_AVAILABLE


def dust3r_memory_add(text: str, namespace: str = "dust3r") -> str:
    """Store a note in the OKTIMAS memory layer under the DUSt3R namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dust3r_memory_search(query: str, namespace: str = "dust3r", k: int = 3) -> list:
    """Search OKTIMAS memory for DUSt3R notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dust3r_get_info() -> dict:
    """Return DUSt3R integration info for discovery/registry."""
    return {
        "name": "DUSt3R",
        "repo": "https://github.com/naver/dust3r",
        "license": "unverified",
        "kind": "adapter",
        "available": _DUST3R_AVAILABLE,
        "load_error": _DUST3R_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dust3r_available",
            "dust3r_memory_add",
            "dust3r_memory_search",
        ],
    }


__all__ = [
    "is_dust3r_available",
    "dust3r_memory_add",
    "dust3r_memory_search",
    "dust3r_get_info",
]

if _DUST3R_AVAILABLE:
    _logger.info("DUSt3R adapter configured")
else:
    _logger.debug("DUSt3R adapter not configured")
