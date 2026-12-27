"""vhs integration for OKTIMAS.

vhs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/charmbracelet/vhs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VHS_URL',)
_VHS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VHS_ENDPOINT = _val
        break
_VHS_AVAILABLE = bool(_VHS_ENDPOINT)
_VHS_IMPORT_ERROR = None if _VHS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vhs adapter"
)


_logger = logging.getLogger("oktimas.vhs")


def is_vhs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VHS_AVAILABLE


def vhs_memory_add(text: str, namespace: str = "vhs") -> str:
    """Store a note in the OKTIMAS memory layer under the vhs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vhs_memory_search(query: str, namespace: str = "vhs", k: int = 3) -> list:
    """Search OKTIMAS memory for vhs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vhs_get_info() -> dict:
    """Return vhs integration info for discovery/registry."""
    return {
        "name": "vhs",
        "repo": "https://github.com/charmbracelet/vhs",
        "license": "unverified",
        "kind": "adapter",
        "available": _VHS_AVAILABLE,
        "load_error": _VHS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vhs_available",
            "vhs_memory_add",
            "vhs_memory_search",
        ],
    }


__all__ = [
    "is_vhs_available",
    "vhs_memory_add",
    "vhs_memory_search",
    "vhs_get_info",
]

if _VHS_AVAILABLE:
    _logger.info("vhs adapter configured")
else:
    _logger.debug("vhs adapter not configured")
