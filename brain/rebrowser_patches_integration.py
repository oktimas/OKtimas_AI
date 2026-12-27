"""Rebrowser Patches integration for OKTIMAS.

Rebrowser Patches (unverified) [34] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rebrowser/rebrowser-patches

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REBROWSER_PATCHES_URL',)
_REBROWSER_PATCHES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REBROWSER_PATCHES_ENDPOINT = _val
        break
_REBROWSER_PATCHES_AVAILABLE = bool(_REBROWSER_PATCHES_ENDPOINT)
_REBROWSER_PATCHES_IMPORT_ERROR = None if _REBROWSER_PATCHES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rebrowser Patches adapter"
)


_logger = logging.getLogger("oktimas.rebrowser_patches")


def is_rebrowser_patches_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REBROWSER_PATCHES_AVAILABLE


def rebrowser_patches_memory_add(text: str, namespace: str = "rebrowser_patches") -> str:
    """Store a note in the OKTIMAS memory layer under the Rebrowser Patches namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rebrowser_patches_memory_search(query: str, namespace: str = "rebrowser_patches", k: int = 3) -> list:
    """Search OKTIMAS memory for Rebrowser Patches notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rebrowser_patches_get_info() -> dict:
    """Return Rebrowser Patches integration info for discovery/registry."""
    return {
        "name": "Rebrowser Patches",
        "repo": "https://github.com/rebrowser/rebrowser-patches",
        "license": "unverified",
        "kind": "adapter",
        "available": _REBROWSER_PATCHES_AVAILABLE,
        "load_error": _REBROWSER_PATCHES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rebrowser_patches_available",
            "rebrowser_patches_memory_add",
            "rebrowser_patches_memory_search",
        ],
    }


__all__ = [
    "is_rebrowser_patches_available",
    "rebrowser_patches_memory_add",
    "rebrowser_patches_memory_search",
    "rebrowser_patches_get_info",
]

if _REBROWSER_PATCHES_AVAILABLE:
    _logger.info("Rebrowser Patches adapter configured")
else:
    _logger.debug("Rebrowser Patches adapter not configured")
