"""globalthreatmap integration for OKTIMAS.

globalthreatmap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unicodeveloper/globalthreatmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLOBALTHREATMAP_URL',)
_GLOBALTHREATMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLOBALTHREATMAP_ENDPOINT = _val
        break
_GLOBALTHREATMAP_AVAILABLE = bool(_GLOBALTHREATMAP_ENDPOINT)
_GLOBALTHREATMAP_IMPORT_ERROR = None if _GLOBALTHREATMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the globalthreatmap adapter"
)


_logger = logging.getLogger("oktimas.globalthreatmap")


def is_globalthreatmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLOBALTHREATMAP_AVAILABLE


def globalthreatmap_memory_add(text: str, namespace: str = "globalthreatmap") -> str:
    """Store a note in the OKTIMAS memory layer under the globalthreatmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def globalthreatmap_memory_search(query: str, namespace: str = "globalthreatmap", k: int = 3) -> list:
    """Search OKTIMAS memory for globalthreatmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def globalthreatmap_get_info() -> dict:
    """Return globalthreatmap integration info for discovery/registry."""
    return {
        "name": "globalthreatmap",
        "repo": "https://github.com/unicodeveloper/globalthreatmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLOBALTHREATMAP_AVAILABLE,
        "load_error": _GLOBALTHREATMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_globalthreatmap_available",
            "globalthreatmap_memory_add",
            "globalthreatmap_memory_search",
        ],
    }


__all__ = [
    "is_globalthreatmap_available",
    "globalthreatmap_memory_add",
    "globalthreatmap_memory_search",
    "globalthreatmap_get_info",
]

if _GLOBALTHREATMAP_AVAILABLE:
    _logger.info("globalthreatmap adapter configured")
else:
    _logger.debug("globalthreatmap adapter not configured")
