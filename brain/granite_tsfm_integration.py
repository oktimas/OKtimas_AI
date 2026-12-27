"""Granite TSFM integration for OKTIMAS.

Granite TSFM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ibm-granite/granite-tsfm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRANITE_TSFM_URL',)
_GRANITE_TSFM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRANITE_TSFM_ENDPOINT = _val
        break
_GRANITE_TSFM_AVAILABLE = bool(_GRANITE_TSFM_ENDPOINT)
_GRANITE_TSFM_IMPORT_ERROR = None if _GRANITE_TSFM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Granite TSFM adapter"
)


_logger = logging.getLogger("oktimas.granite_tsfm")


def is_granite_tsfm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRANITE_TSFM_AVAILABLE


def granite_tsfm_memory_add(text: str, namespace: str = "granite_tsfm") -> str:
    """Store a note in the OKTIMAS memory layer under the Granite TSFM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def granite_tsfm_memory_search(query: str, namespace: str = "granite_tsfm", k: int = 3) -> list:
    """Search OKTIMAS memory for Granite TSFM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def granite_tsfm_get_info() -> dict:
    """Return Granite TSFM integration info for discovery/registry."""
    return {
        "name": "Granite TSFM",
        "repo": "https://github.com/ibm-granite/granite-tsfm",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRANITE_TSFM_AVAILABLE,
        "load_error": _GRANITE_TSFM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_granite_tsfm_available",
            "granite_tsfm_memory_add",
            "granite_tsfm_memory_search",
        ],
    }


__all__ = [
    "is_granite_tsfm_available",
    "granite_tsfm_memory_add",
    "granite_tsfm_memory_search",
    "granite_tsfm_get_info",
]

if _GRANITE_TSFM_AVAILABLE:
    _logger.info("Granite TSFM adapter configured")
else:
    _logger.debug("Granite TSFM adapter not configured")
