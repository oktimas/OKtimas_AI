"""festvox/festival integration for OKTIMAS.

festvox/festival (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/festvox/festival

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FESTVOX_FESTIVAL_URL',)
_FESTVOX_FESTIVAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FESTVOX_FESTIVAL_ENDPOINT = _val
        break
_FESTVOX_FESTIVAL_AVAILABLE = bool(_FESTVOX_FESTIVAL_ENDPOINT)
_FESTVOX_FESTIVAL_IMPORT_ERROR = None if _FESTVOX_FESTIVAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the festvox/festival adapter"
)


_logger = logging.getLogger("oktimas.festvox_festival")


def is_festvox_festival_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FESTVOX_FESTIVAL_AVAILABLE


def festvox_festival_memory_add(text: str, namespace: str = "festvox_festival") -> str:
    """Store a note in the OKTIMAS memory layer under the festvox/festival namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def festvox_festival_memory_search(query: str, namespace: str = "festvox_festival", k: int = 3) -> list:
    """Search OKTIMAS memory for festvox/festival notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def festvox_festival_get_info() -> dict:
    """Return festvox/festival integration info for discovery/registry."""
    return {
        "name": "festvox/festival",
        "repo": "https://github.com/festvox/festival",
        "license": "unverified",
        "kind": "adapter",
        "available": _FESTVOX_FESTIVAL_AVAILABLE,
        "load_error": _FESTVOX_FESTIVAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_festvox_festival_available",
            "festvox_festival_memory_add",
            "festvox_festival_memory_search",
        ],
    }


__all__ = [
    "is_festvox_festival_available",
    "festvox_festival_memory_add",
    "festvox_festival_memory_search",
    "festvox_festival_get_info",
]

if _FESTVOX_FESTIVAL_AVAILABLE:
    _logger.info("festvox/festival adapter configured")
else:
    _logger.debug("festvox/festival adapter not configured")
