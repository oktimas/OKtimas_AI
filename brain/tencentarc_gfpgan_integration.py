"""GFPGAN integration for OKTIMAS.

GFPGAN (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tencentarc/gfpgan

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENCENTARC_GFPGAN_URL',)
_TENCENTARC_GFPGAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENCENTARC_GFPGAN_ENDPOINT = _val
        break
_TENCENTARC_GFPGAN_AVAILABLE = bool(_TENCENTARC_GFPGAN_ENDPOINT)
_TENCENTARC_GFPGAN_IMPORT_ERROR = None if _TENCENTARC_GFPGAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GFPGAN adapter"
)


_logger = logging.getLogger("oktimas.tencentarc_gfpgan")


def is_tencentarc_gfpgan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENCENTARC_GFPGAN_AVAILABLE


def tencentarc_gfpgan_memory_add(text: str, namespace: str = "tencentarc_gfpgan") -> str:
    """Store a note in the OKTIMAS memory layer under the GFPGAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tencentarc_gfpgan_memory_search(query: str, namespace: str = "tencentarc_gfpgan", k: int = 3) -> list:
    """Search OKTIMAS memory for GFPGAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tencentarc_gfpgan_get_info() -> dict:
    """Return GFPGAN integration info for discovery/registry."""
    return {
        "name": "GFPGAN",
        "repo": "https://github.com/tencentarc/gfpgan",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _TENCENTARC_GFPGAN_AVAILABLE,
        "load_error": _TENCENTARC_GFPGAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tencentarc_gfpgan_available",
            "tencentarc_gfpgan_memory_add",
            "tencentarc_gfpgan_memory_search",
        ],
    }


__all__ = [
    "is_tencentarc_gfpgan_available",
    "tencentarc_gfpgan_memory_add",
    "tencentarc_gfpgan_memory_search",
    "tencentarc_gfpgan_get_info",
]

if _TENCENTARC_GFPGAN_AVAILABLE:
    _logger.info("GFPGAN adapter configured")
else:
    _logger.debug("GFPGAN adapter not configured")
