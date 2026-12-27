"""xoolive/traffic integration for OKTIMAS.

xoolive/traffic (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xoolive/traffic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XOOLIVE_TRAFFIC_URL',)
_XOOLIVE_TRAFFIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XOOLIVE_TRAFFIC_ENDPOINT = _val
        break
_XOOLIVE_TRAFFIC_AVAILABLE = bool(_XOOLIVE_TRAFFIC_ENDPOINT)
_XOOLIVE_TRAFFIC_IMPORT_ERROR = None if _XOOLIVE_TRAFFIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xoolive/traffic adapter"
)


_logger = logging.getLogger("oktimas.xoolive_traffic")


def is_xoolive_traffic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XOOLIVE_TRAFFIC_AVAILABLE


def xoolive_traffic_memory_add(text: str, namespace: str = "xoolive_traffic") -> str:
    """Store a note in the OKTIMAS memory layer under the xoolive/traffic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xoolive_traffic_memory_search(query: str, namespace: str = "xoolive_traffic", k: int = 3) -> list:
    """Search OKTIMAS memory for xoolive/traffic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xoolive_traffic_get_info() -> dict:
    """Return xoolive/traffic integration info for discovery/registry."""
    return {
        "name": "xoolive/traffic",
        "repo": "https://github.com/xoolive/traffic",
        "license": "unverified",
        "kind": "adapter",
        "available": _XOOLIVE_TRAFFIC_AVAILABLE,
        "load_error": _XOOLIVE_TRAFFIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xoolive_traffic_available",
            "xoolive_traffic_memory_add",
            "xoolive_traffic_memory_search",
        ],
    }


__all__ = [
    "is_xoolive_traffic_available",
    "xoolive_traffic_memory_add",
    "xoolive_traffic_memory_search",
    "xoolive_traffic_get_info",
]

if _XOOLIVE_TRAFFIC_AVAILABLE:
    _logger.info("xoolive/traffic adapter configured")
else:
    _logger.debug("xoolive/traffic adapter not configured")
