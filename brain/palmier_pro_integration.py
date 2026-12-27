"""palmier-pro integration for OKTIMAS.

palmier-pro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/palmier-io/palmier-pro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PALMIER_PRO_URL',)
_PALMIER_PRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PALMIER_PRO_ENDPOINT = _val
        break
_PALMIER_PRO_AVAILABLE = bool(_PALMIER_PRO_ENDPOINT)
_PALMIER_PRO_IMPORT_ERROR = None if _PALMIER_PRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the palmier-pro adapter"
)


_logger = logging.getLogger("oktimas.palmier_pro")


def is_palmier_pro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PALMIER_PRO_AVAILABLE


def palmier_pro_memory_add(text: str, namespace: str = "palmier_pro") -> str:
    """Store a note in the OKTIMAS memory layer under the palmier-pro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def palmier_pro_memory_search(query: str, namespace: str = "palmier_pro", k: int = 3) -> list:
    """Search OKTIMAS memory for palmier-pro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def palmier_pro_get_info() -> dict:
    """Return palmier-pro integration info for discovery/registry."""
    return {
        "name": "palmier-pro",
        "repo": "https://github.com/palmier-io/palmier-pro",
        "license": "unverified",
        "kind": "adapter",
        "available": _PALMIER_PRO_AVAILABLE,
        "load_error": _PALMIER_PRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_palmier_pro_available",
            "palmier_pro_memory_add",
            "palmier_pro_memory_search",
        ],
    }


__all__ = [
    "is_palmier_pro_available",
    "palmier_pro_memory_add",
    "palmier_pro_memory_search",
    "palmier_pro_get_info",
]

if _PALMIER_PRO_AVAILABLE:
    _logger.info("palmier-pro adapter configured")
else:
    _logger.debug("palmier-pro adapter not configured")
