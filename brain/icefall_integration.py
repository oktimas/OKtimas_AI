"""icefall integration for OKTIMAS.

icefall (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/k2-fsa/icefall

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ICEFALL_URL',)
_ICEFALL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICEFALL_ENDPOINT = _val
        break
_ICEFALL_AVAILABLE = bool(_ICEFALL_ENDPOINT)
_ICEFALL_IMPORT_ERROR = None if _ICEFALL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the icefall adapter"
)


_logger = logging.getLogger("oktimas.icefall")


def is_icefall_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICEFALL_AVAILABLE


def icefall_memory_add(text: str, namespace: str = "icefall") -> str:
    """Store a note in the OKTIMAS memory layer under the icefall namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def icefall_memory_search(query: str, namespace: str = "icefall", k: int = 3) -> list:
    """Search OKTIMAS memory for icefall notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def icefall_get_info() -> dict:
    """Return icefall integration info for discovery/registry."""
    return {
        "name": "icefall",
        "repo": "https://github.com/k2-fsa/icefall",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICEFALL_AVAILABLE,
        "load_error": _ICEFALL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_icefall_available",
            "icefall_memory_add",
            "icefall_memory_search",
        ],
    }


__all__ = [
    "is_icefall_available",
    "icefall_memory_add",
    "icefall_memory_search",
    "icefall_get_info",
]

if _ICEFALL_AVAILABLE:
    _logger.info("icefall adapter configured")
else:
    _logger.debug("icefall adapter not configured")
