"""TopoToolbox/topotoolbox integration for OKTIMAS.

TopoToolbox/topotoolbox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TopoToolbox/topotoolbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOPOTOOLBOX_TOPOTOOLBOX_URL',)
_TOPOTOOLBOX_TOPOTOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOPOTOOLBOX_TOPOTOOLBOX_ENDPOINT = _val
        break
_TOPOTOOLBOX_TOPOTOOLBOX_AVAILABLE = bool(_TOPOTOOLBOX_TOPOTOOLBOX_ENDPOINT)
_TOPOTOOLBOX_TOPOTOOLBOX_IMPORT_ERROR = None if _TOPOTOOLBOX_TOPOTOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TopoToolbox/topotoolbox adapter"
)


_logger = logging.getLogger("oktimas.topotoolbox_topotoolbox")


def is_topotoolbox_topotoolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOPOTOOLBOX_TOPOTOOLBOX_AVAILABLE


def topotoolbox_topotoolbox_memory_add(text: str, namespace: str = "topotoolbox_topotoolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the TopoToolbox/topotoolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def topotoolbox_topotoolbox_memory_search(query: str, namespace: str = "topotoolbox_topotoolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for TopoToolbox/topotoolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def topotoolbox_topotoolbox_get_info() -> dict:
    """Return TopoToolbox/topotoolbox integration info for discovery/registry."""
    return {
        "name": "TopoToolbox/topotoolbox",
        "repo": "https://github.com/TopoToolbox/topotoolbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOPOTOOLBOX_TOPOTOOLBOX_AVAILABLE,
        "load_error": _TOPOTOOLBOX_TOPOTOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_topotoolbox_topotoolbox_available",
            "topotoolbox_topotoolbox_memory_add",
            "topotoolbox_topotoolbox_memory_search",
        ],
    }


__all__ = [
    "is_topotoolbox_topotoolbox_available",
    "topotoolbox_topotoolbox_memory_add",
    "topotoolbox_topotoolbox_memory_search",
    "topotoolbox_topotoolbox_get_info",
]

if _TOPOTOOLBOX_TOPOTOOLBOX_AVAILABLE:
    _logger.info("TopoToolbox/topotoolbox adapter configured")
else:
    _logger.debug("TopoToolbox/topotoolbox adapter not configured")
