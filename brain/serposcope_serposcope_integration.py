"""serposcope/serposcope integration for OKTIMAS.

serposcope/serposcope (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/serposcope/serposcope

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SERPOSCOPE_SERPOSCOPE_URL',)
_SERPOSCOPE_SERPOSCOPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERPOSCOPE_SERPOSCOPE_ENDPOINT = _val
        break
_SERPOSCOPE_SERPOSCOPE_AVAILABLE = bool(_SERPOSCOPE_SERPOSCOPE_ENDPOINT)
_SERPOSCOPE_SERPOSCOPE_IMPORT_ERROR = None if _SERPOSCOPE_SERPOSCOPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the serposcope/serposcope adapter"
)


_logger = logging.getLogger("oktimas.serposcope_serposcope")


def is_serposcope_serposcope_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERPOSCOPE_SERPOSCOPE_AVAILABLE


def serposcope_serposcope_memory_add(text: str, namespace: str = "serposcope_serposcope") -> str:
    """Store a note in the OKTIMAS memory layer under the serposcope/serposcope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def serposcope_serposcope_memory_search(query: str, namespace: str = "serposcope_serposcope", k: int = 3) -> list:
    """Search OKTIMAS memory for serposcope/serposcope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def serposcope_serposcope_get_info() -> dict:
    """Return serposcope/serposcope integration info for discovery/registry."""
    return {
        "name": "serposcope/serposcope",
        "repo": "https://github.com/serposcope/serposcope",
        "license": "unverified",
        "kind": "adapter",
        "available": _SERPOSCOPE_SERPOSCOPE_AVAILABLE,
        "load_error": _SERPOSCOPE_SERPOSCOPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_serposcope_serposcope_available",
            "serposcope_serposcope_memory_add",
            "serposcope_serposcope_memory_search",
        ],
    }


__all__ = [
    "is_serposcope_serposcope_available",
    "serposcope_serposcope_memory_add",
    "serposcope_serposcope_memory_search",
    "serposcope_serposcope_get_info",
]

if _SERPOSCOPE_SERPOSCOPE_AVAILABLE:
    _logger.info("serposcope/serposcope adapter configured")
else:
    _logger.debug("serposcope/serposcope adapter not configured")
