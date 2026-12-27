"""nexent integration for OKTIMAS.

nexent (MIT) [70] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ModelEngine-Group/nexent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXENT_URL',)
_NEXENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXENT_ENDPOINT = _val
        break
_NEXENT_AVAILABLE = bool(_NEXENT_ENDPOINT)
_NEXENT_IMPORT_ERROR = None if _NEXENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nexent adapter"
)


_logger = logging.getLogger("oktimas.nexent")


def is_nexent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXENT_AVAILABLE


def nexent_memory_add(text: str, namespace: str = "nexent") -> str:
    """Store a note in the OKTIMAS memory layer under the nexent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nexent_memory_search(query: str, namespace: str = "nexent", k: int = 3) -> list:
    """Search OKTIMAS memory for nexent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nexent_get_info() -> dict:
    """Return nexent integration info for discovery/registry."""
    return {
        "name": "nexent",
        "repo": "https://github.com/ModelEngine-Group/nexent",
        "license": "MIT",
        "kind": "adapter",
        "available": _NEXENT_AVAILABLE,
        "load_error": _NEXENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nexent_available",
            "nexent_memory_add",
            "nexent_memory_search",
        ],
    }


__all__ = [
    "is_nexent_available",
    "nexent_memory_add",
    "nexent_memory_search",
    "nexent_get_info",
]

if _NEXENT_AVAILABLE:
    _logger.info("nexent adapter configured")
else:
    _logger.debug("nexent adapter not configured")
