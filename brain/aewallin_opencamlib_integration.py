"""aewallin/opencamlib integration for OKTIMAS.

aewallin/opencamlib (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aewallin/opencamlib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AEWALLIN_OPENCAMLIB_URL',)
_AEWALLIN_OPENCAMLIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AEWALLIN_OPENCAMLIB_ENDPOINT = _val
        break
_AEWALLIN_OPENCAMLIB_AVAILABLE = bool(_AEWALLIN_OPENCAMLIB_ENDPOINT)
_AEWALLIN_OPENCAMLIB_IMPORT_ERROR = None if _AEWALLIN_OPENCAMLIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aewallin/opencamlib adapter"
)


_logger = logging.getLogger("oktimas.aewallin_opencamlib")


def is_aewallin_opencamlib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AEWALLIN_OPENCAMLIB_AVAILABLE


def aewallin_opencamlib_memory_add(text: str, namespace: str = "aewallin_opencamlib") -> str:
    """Store a note in the OKTIMAS memory layer under the aewallin/opencamlib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aewallin_opencamlib_memory_search(query: str, namespace: str = "aewallin_opencamlib", k: int = 3) -> list:
    """Search OKTIMAS memory for aewallin/opencamlib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aewallin_opencamlib_get_info() -> dict:
    """Return aewallin/opencamlib integration info for discovery/registry."""
    return {
        "name": "aewallin/opencamlib",
        "repo": "https://github.com/aewallin/opencamlib",
        "license": "unverified",
        "kind": "adapter",
        "available": _AEWALLIN_OPENCAMLIB_AVAILABLE,
        "load_error": _AEWALLIN_OPENCAMLIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aewallin_opencamlib_available",
            "aewallin_opencamlib_memory_add",
            "aewallin_opencamlib_memory_search",
        ],
    }


__all__ = [
    "is_aewallin_opencamlib_available",
    "aewallin_opencamlib_memory_add",
    "aewallin_opencamlib_memory_search",
    "aewallin_opencamlib_get_info",
]

if _AEWALLIN_OPENCAMLIB_AVAILABLE:
    _logger.info("aewallin/opencamlib adapter configured")
else:
    _logger.debug("aewallin/opencamlib adapter not configured")
