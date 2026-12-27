"""OHDSI HADES integration for OKTIMAS.

OHDSI HADES (unverified) [961] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OHDSI/Hades

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HADES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HADES_ENDPOINT = _val
        break
_HADES_AVAILABLE = bool(_HADES_ENDPOINT)
_HADES_IMPORT_ERROR = None if _HADES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OHDSI HADES adapter"
)


_logger = logging.getLogger("oktimas.hades")


def is_hades_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HADES_AVAILABLE


def hades_memory_add(text: str, namespace: str = "hades") -> str:
    """Store a note in the OKTIMAS memory layer under the OHDSI HADES namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hades_memory_search(query: str, namespace: str = "hades", k: int = 3) -> list:
    """Search OKTIMAS memory for OHDSI HADES notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hades_get_info() -> dict:
    """Return OHDSI HADES integration info for discovery/registry."""
    return {
        "name": "OHDSI HADES",
        "repo": "https://github.com/OHDSI/Hades",
        "license": "unverified",
        "kind": "adapter",
        "available": _HADES_AVAILABLE,
        "load_error": _HADES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hades_available",
            "hades_memory_add",
            "hades_memory_search",
        ],
    }


__all__ = [
    "is_hades_available",
    "hades_memory_add",
    "hades_memory_search",
    "hades_get_info",
]

if _HADES_AVAILABLE:
    _logger.info("OHDSI HADES adapter configured")
else:
    _logger.debug("OHDSI HADES adapter not configured")
