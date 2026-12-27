"""MiroThinker integration for OKTIMAS.

MiroThinker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/miromindai/mirothinker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIROTHINKER_URL',)
_MIROTHINKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIROTHINKER_ENDPOINT = _val
        break
_MIROTHINKER_AVAILABLE = bool(_MIROTHINKER_ENDPOINT)
_MIROTHINKER_IMPORT_ERROR = None if _MIROTHINKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MiroThinker adapter"
)


_logger = logging.getLogger("oktimas.mirothinker")


def is_mirothinker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIROTHINKER_AVAILABLE


def mirothinker_memory_add(text: str, namespace: str = "mirothinker") -> str:
    """Store a note in the OKTIMAS memory layer under the MiroThinker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mirothinker_memory_search(query: str, namespace: str = "mirothinker", k: int = 3) -> list:
    """Search OKTIMAS memory for MiroThinker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mirothinker_get_info() -> dict:
    """Return MiroThinker integration info for discovery/registry."""
    return {
        "name": "MiroThinker",
        "repo": "https://github.com/miromindai/mirothinker",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIROTHINKER_AVAILABLE,
        "load_error": _MIROTHINKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mirothinker_available",
            "mirothinker_memory_add",
            "mirothinker_memory_search",
        ],
    }


__all__ = [
    "is_mirothinker_available",
    "mirothinker_memory_add",
    "mirothinker_memory_search",
    "mirothinker_get_info",
]

if _MIROTHINKER_AVAILABLE:
    _logger.info("MiroThinker adapter configured")
else:
    _logger.debug("MiroThinker adapter not configured")
