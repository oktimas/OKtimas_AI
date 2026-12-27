"""brigade integration for OKTIMAS.

brigade (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spinabot/brigade

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRIGADE_URL',)
_BRIGADE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRIGADE_ENDPOINT = _val
        break
_BRIGADE_AVAILABLE = bool(_BRIGADE_ENDPOINT)
_BRIGADE_IMPORT_ERROR = None if _BRIGADE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the brigade adapter"
)


_logger = logging.getLogger("oktimas.brigade")


def is_brigade_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRIGADE_AVAILABLE


def brigade_memory_add(text: str, namespace: str = "brigade") -> str:
    """Store a note in the OKTIMAS memory layer under the brigade namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brigade_memory_search(query: str, namespace: str = "brigade", k: int = 3) -> list:
    """Search OKTIMAS memory for brigade notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brigade_get_info() -> dict:
    """Return brigade integration info for discovery/registry."""
    return {
        "name": "brigade",
        "repo": "https://github.com/spinabot/brigade",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRIGADE_AVAILABLE,
        "load_error": _BRIGADE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brigade_available",
            "brigade_memory_add",
            "brigade_memory_search",
        ],
    }


__all__ = [
    "is_brigade_available",
    "brigade_memory_add",
    "brigade_memory_search",
    "brigade_get_info",
]

if _BRIGADE_AVAILABLE:
    _logger.info("brigade adapter configured")
else:
    _logger.debug("brigade adapter not configured")
