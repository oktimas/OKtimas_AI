"""meadiode/cq_gears integration for OKTIMAS.

meadiode/cq_gears (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meadiode/cq_gears

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEADIODE_CQ_GEARS_URL',)
_MEADIODE_CQ_GEARS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEADIODE_CQ_GEARS_ENDPOINT = _val
        break
_MEADIODE_CQ_GEARS_AVAILABLE = bool(_MEADIODE_CQ_GEARS_ENDPOINT)
_MEADIODE_CQ_GEARS_IMPORT_ERROR = None if _MEADIODE_CQ_GEARS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the meadiode/cq_gears adapter"
)


_logger = logging.getLogger("oktimas.meadiode_cq_gears")


def is_meadiode_cq_gears_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEADIODE_CQ_GEARS_AVAILABLE


def meadiode_cq_gears_memory_add(text: str, namespace: str = "meadiode_cq_gears") -> str:
    """Store a note in the OKTIMAS memory layer under the meadiode/cq_gears namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meadiode_cq_gears_memory_search(query: str, namespace: str = "meadiode_cq_gears", k: int = 3) -> list:
    """Search OKTIMAS memory for meadiode/cq_gears notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meadiode_cq_gears_get_info() -> dict:
    """Return meadiode/cq_gears integration info for discovery/registry."""
    return {
        "name": "meadiode/cq_gears",
        "repo": "https://github.com/meadiode/cq_gears",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEADIODE_CQ_GEARS_AVAILABLE,
        "load_error": _MEADIODE_CQ_GEARS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meadiode_cq_gears_available",
            "meadiode_cq_gears_memory_add",
            "meadiode_cq_gears_memory_search",
        ],
    }


__all__ = [
    "is_meadiode_cq_gears_available",
    "meadiode_cq_gears_memory_add",
    "meadiode_cq_gears_memory_search",
    "meadiode_cq_gears_get_info",
]

if _MEADIODE_CQ_GEARS_AVAILABLE:
    _logger.info("meadiode/cq_gears adapter configured")
else:
    _logger.debug("meadiode/cq_gears adapter not configured")
