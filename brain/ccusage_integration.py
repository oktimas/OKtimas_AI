"""ccusage integration for OKTIMAS.

ccusage (MIT) [B115] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ryoppippi/ccusage

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CCUSAGE_DIR',)
_CCUSAGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CCUSAGE_ENDPOINT = _val
        break
_CCUSAGE_AVAILABLE = bool(_CCUSAGE_ENDPOINT)
_CCUSAGE_IMPORT_ERROR = None if _CCUSAGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ccusage adapter"
)


_logger = logging.getLogger("oktimas.ccusage")


def is_ccusage_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CCUSAGE_AVAILABLE


def ccusage_memory_add(text: str, namespace: str = "ccusage") -> str:
    """Store a note in the OKTIMAS memory layer under the ccusage namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ccusage_memory_search(query: str, namespace: str = "ccusage", k: int = 3) -> list:
    """Search OKTIMAS memory for ccusage notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ccusage_get_info() -> dict:
    """Return ccusage integration info for discovery/registry."""
    return {
        "name": "ccusage",
        "repo": "https://github.com/ryoppippi/ccusage",
        "license": "MIT",
        "kind": "adapter",
        "available": _CCUSAGE_AVAILABLE,
        "load_error": _CCUSAGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ccusage_available",
            "ccusage_memory_add",
            "ccusage_memory_search",
        ],
    }


__all__ = [
    "is_ccusage_available",
    "ccusage_memory_add",
    "ccusage_memory_search",
    "ccusage_get_info",
]

if _CCUSAGE_AVAILABLE:
    _logger.info("ccusage adapter configured")
else:
    _logger.debug("ccusage adapter not configured")
