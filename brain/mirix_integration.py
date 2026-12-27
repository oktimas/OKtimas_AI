"""MIRIX integration for OKTIMAS.

MIRIX (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mirix-AI/MIRIX

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIRIX_URL',)
_MIRIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIRIX_ENDPOINT = _val
        break
_MIRIX_AVAILABLE = bool(_MIRIX_ENDPOINT)
_MIRIX_IMPORT_ERROR = None if _MIRIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MIRIX adapter"
)


_logger = logging.getLogger("oktimas.mirix")


def is_mirix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIRIX_AVAILABLE


def mirix_memory_add(text: str, namespace: str = "mirix") -> str:
    """Store a note in the OKTIMAS memory layer under the MIRIX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mirix_memory_search(query: str, namespace: str = "mirix", k: int = 3) -> list:
    """Search OKTIMAS memory for MIRIX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mirix_get_info() -> dict:
    """Return MIRIX integration info for discovery/registry."""
    return {
        "name": "MIRIX",
        "repo": "https://github.com/Mirix-AI/MIRIX",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIRIX_AVAILABLE,
        "load_error": _MIRIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mirix_available",
            "mirix_memory_add",
            "mirix_memory_search",
        ],
    }


__all__ = [
    "is_mirix_available",
    "mirix_memory_add",
    "mirix_memory_search",
    "mirix_get_info",
]

if _MIRIX_AVAILABLE:
    _logger.info("MIRIX adapter configured")
else:
    _logger.debug("MIRIX adapter not configured")
