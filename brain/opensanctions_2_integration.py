"""opensanctions integration for OKTIMAS.

opensanctions (unverified) [1566] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensanctions/opensanctions

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSANCTIONS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSANCTIONS_2_ENDPOINT = _val
        break
_OPENSANCTIONS_2_AVAILABLE = bool(_OPENSANCTIONS_2_ENDPOINT)
_OPENSANCTIONS_2_IMPORT_ERROR = None if _OPENSANCTIONS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opensanctions adapter"
)


_logger = logging.getLogger("oktimas.opensanctions_2")


def is_opensanctions_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSANCTIONS_2_AVAILABLE


def opensanctions_2_memory_add(text: str, namespace: str = "opensanctions_2") -> str:
    """Store a note in the OKTIMAS memory layer under the opensanctions namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensanctions_2_memory_search(query: str, namespace: str = "opensanctions_2", k: int = 3) -> list:
    """Search OKTIMAS memory for opensanctions notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensanctions_2_get_info() -> dict:
    """Return opensanctions integration info for discovery/registry."""
    return {
        "name": "opensanctions",
        "repo": "https://github.com/opensanctions/opensanctions",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSANCTIONS_2_AVAILABLE,
        "load_error": _OPENSANCTIONS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensanctions_2_available",
            "opensanctions_2_memory_add",
            "opensanctions_2_memory_search",
        ],
    }


__all__ = [
    "is_opensanctions_2_available",
    "opensanctions_2_memory_add",
    "opensanctions_2_memory_search",
    "opensanctions_2_get_info",
]

if _OPENSANCTIONS_2_AVAILABLE:
    _logger.info("opensanctions adapter configured")
else:
    _logger.debug("opensanctions adapter not configured")
