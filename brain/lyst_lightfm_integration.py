"""lyst/lightfm integration for OKTIMAS.

lyst/lightfm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lyst/lightfm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LYST_LIGHTFM_URL',)
_LYST_LIGHTFM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LYST_LIGHTFM_ENDPOINT = _val
        break
_LYST_LIGHTFM_AVAILABLE = bool(_LYST_LIGHTFM_ENDPOINT)
_LYST_LIGHTFM_IMPORT_ERROR = None if _LYST_LIGHTFM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lyst/lightfm adapter"
)


_logger = logging.getLogger("oktimas.lyst_lightfm")


def is_lyst_lightfm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LYST_LIGHTFM_AVAILABLE


def lyst_lightfm_memory_add(text: str, namespace: str = "lyst_lightfm") -> str:
    """Store a note in the OKTIMAS memory layer under the lyst/lightfm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lyst_lightfm_memory_search(query: str, namespace: str = "lyst_lightfm", k: int = 3) -> list:
    """Search OKTIMAS memory for lyst/lightfm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lyst_lightfm_get_info() -> dict:
    """Return lyst/lightfm integration info for discovery/registry."""
    return {
        "name": "lyst/lightfm",
        "repo": "https://github.com/lyst/lightfm",
        "license": "unverified",
        "kind": "adapter",
        "available": _LYST_LIGHTFM_AVAILABLE,
        "load_error": _LYST_LIGHTFM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lyst_lightfm_available",
            "lyst_lightfm_memory_add",
            "lyst_lightfm_memory_search",
        ],
    }


__all__ = [
    "is_lyst_lightfm_available",
    "lyst_lightfm_memory_add",
    "lyst_lightfm_memory_search",
    "lyst_lightfm_get_info",
]

if _LYST_LIGHTFM_AVAILABLE:
    _logger.info("lyst/lightfm adapter configured")
else:
    _logger.debug("lyst/lightfm adapter not configured")
