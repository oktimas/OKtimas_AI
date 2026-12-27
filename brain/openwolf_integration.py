"""OpenWolf integration for OKTIMAS.

OpenWolf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cytostack/openwolf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWOLF_URL',)
_OPENWOLF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWOLF_ENDPOINT = _val
        break
_OPENWOLF_AVAILABLE = bool(_OPENWOLF_ENDPOINT)
_OPENWOLF_IMPORT_ERROR = None if _OPENWOLF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenWolf adapter"
)


_logger = logging.getLogger("oktimas.openwolf")


def is_openwolf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWOLF_AVAILABLE


def openwolf_memory_add(text: str, namespace: str = "openwolf") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenWolf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwolf_memory_search(query: str, namespace: str = "openwolf", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenWolf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwolf_get_info() -> dict:
    """Return OpenWolf integration info for discovery/registry."""
    return {
        "name": "OpenWolf",
        "repo": "https://github.com/cytostack/openwolf",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWOLF_AVAILABLE,
        "load_error": _OPENWOLF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwolf_available",
            "openwolf_memory_add",
            "openwolf_memory_search",
        ],
    }


__all__ = [
    "is_openwolf_available",
    "openwolf_memory_add",
    "openwolf_memory_search",
    "openwolf_get_info",
]

if _OPENWOLF_AVAILABLE:
    _logger.info("OpenWolf adapter configured")
else:
    _logger.debug("OpenWolf adapter not configured")
