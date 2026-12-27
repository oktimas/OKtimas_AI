"""clawpanel integration for OKTIMAS.

clawpanel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qingchencloud/clawpanel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAWPANEL_URL',)
_CLAWPANEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAWPANEL_ENDPOINT = _val
        break
_CLAWPANEL_AVAILABLE = bool(_CLAWPANEL_ENDPOINT)
_CLAWPANEL_IMPORT_ERROR = None if _CLAWPANEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the clawpanel adapter"
)


_logger = logging.getLogger("oktimas.clawpanel")


def is_clawpanel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAWPANEL_AVAILABLE


def clawpanel_memory_add(text: str, namespace: str = "clawpanel") -> str:
    """Store a note in the OKTIMAS memory layer under the clawpanel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clawpanel_memory_search(query: str, namespace: str = "clawpanel", k: int = 3) -> list:
    """Search OKTIMAS memory for clawpanel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clawpanel_get_info() -> dict:
    """Return clawpanel integration info for discovery/registry."""
    return {
        "name": "clawpanel",
        "repo": "https://github.com/qingchencloud/clawpanel",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAWPANEL_AVAILABLE,
        "load_error": _CLAWPANEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clawpanel_available",
            "clawpanel_memory_add",
            "clawpanel_memory_search",
        ],
    }


__all__ = [
    "is_clawpanel_available",
    "clawpanel_memory_add",
    "clawpanel_memory_search",
    "clawpanel_get_info",
]

if _CLAWPANEL_AVAILABLE:
    _logger.info("clawpanel adapter configured")
else:
    _logger.debug("clawpanel adapter not configured")
