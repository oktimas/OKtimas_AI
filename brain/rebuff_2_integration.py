"""rebuff integration for OKTIMAS.

rebuff (unverified) [1465] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/protectai/rebuff

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REBUFF_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REBUFF_2_ENDPOINT = _val
        break
_REBUFF_2_AVAILABLE = bool(_REBUFF_2_ENDPOINT)
_REBUFF_2_IMPORT_ERROR = None if _REBUFF_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rebuff adapter"
)


_logger = logging.getLogger("oktimas.rebuff_2")


def is_rebuff_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REBUFF_2_AVAILABLE


def rebuff_2_memory_add(text: str, namespace: str = "rebuff_2") -> str:
    """Store a note in the OKTIMAS memory layer under the rebuff namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rebuff_2_memory_search(query: str, namespace: str = "rebuff_2", k: int = 3) -> list:
    """Search OKTIMAS memory for rebuff notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rebuff_2_get_info() -> dict:
    """Return rebuff integration info for discovery/registry."""
    return {
        "name": "rebuff",
        "repo": "https://github.com/protectai/rebuff",
        "license": "unverified",
        "kind": "adapter",
        "available": _REBUFF_2_AVAILABLE,
        "load_error": _REBUFF_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rebuff_2_available",
            "rebuff_2_memory_add",
            "rebuff_2_memory_search",
        ],
    }


__all__ = [
    "is_rebuff_2_available",
    "rebuff_2_memory_add",
    "rebuff_2_memory_search",
    "rebuff_2_get_info",
]

if _REBUFF_2_AVAILABLE:
    _logger.info("rebuff adapter configured")
else:
    _logger.debug("rebuff adapter not configured")
