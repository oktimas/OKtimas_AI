"""cmux integration for OKTIMAS.

cmux (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/manaflow-ai/cmux

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CMUX_URL',)
_CMUX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CMUX_ENDPOINT = _val
        break
_CMUX_AVAILABLE = bool(_CMUX_ENDPOINT)
_CMUX_IMPORT_ERROR = None if _CMUX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cmux adapter"
)


_logger = logging.getLogger("oktimas.cmux")


def is_cmux_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CMUX_AVAILABLE


def cmux_memory_add(text: str, namespace: str = "cmux") -> str:
    """Store a note in the OKTIMAS memory layer under the cmux namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cmux_memory_search(query: str, namespace: str = "cmux", k: int = 3) -> list:
    """Search OKTIMAS memory for cmux notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cmux_get_info() -> dict:
    """Return cmux integration info for discovery/registry."""
    return {
        "name": "cmux",
        "repo": "https://github.com/manaflow-ai/cmux",
        "license": "unverified",
        "kind": "adapter",
        "available": _CMUX_AVAILABLE,
        "load_error": _CMUX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cmux_available",
            "cmux_memory_add",
            "cmux_memory_search",
        ],
    }


__all__ = [
    "is_cmux_available",
    "cmux_memory_add",
    "cmux_memory_search",
    "cmux_get_info",
]

if _CMUX_AVAILABLE:
    _logger.info("cmux adapter configured")
else:
    _logger.debug("cmux adapter not configured")
