"""samvera/hyku integration for OKTIMAS.

samvera/hyku (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samvera/hyku

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAMVERA_HYKU_URL',)
_SAMVERA_HYKU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAMVERA_HYKU_ENDPOINT = _val
        break
_SAMVERA_HYKU_AVAILABLE = bool(_SAMVERA_HYKU_ENDPOINT)
_SAMVERA_HYKU_IMPORT_ERROR = None if _SAMVERA_HYKU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the samvera/hyku adapter"
)


_logger = logging.getLogger("oktimas.samvera_hyku")


def is_samvera_hyku_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAMVERA_HYKU_AVAILABLE


def samvera_hyku_memory_add(text: str, namespace: str = "samvera_hyku") -> str:
    """Store a note in the OKTIMAS memory layer under the samvera/hyku namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def samvera_hyku_memory_search(query: str, namespace: str = "samvera_hyku", k: int = 3) -> list:
    """Search OKTIMAS memory for samvera/hyku notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def samvera_hyku_get_info() -> dict:
    """Return samvera/hyku integration info for discovery/registry."""
    return {
        "name": "samvera/hyku",
        "repo": "https://github.com/samvera/hyku",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAMVERA_HYKU_AVAILABLE,
        "load_error": _SAMVERA_HYKU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_samvera_hyku_available",
            "samvera_hyku_memory_add",
            "samvera_hyku_memory_search",
        ],
    }


__all__ = [
    "is_samvera_hyku_available",
    "samvera_hyku_memory_add",
    "samvera_hyku_memory_search",
    "samvera_hyku_get_info",
]

if _SAMVERA_HYKU_AVAILABLE:
    _logger.info("samvera/hyku adapter configured")
else:
    _logger.debug("samvera/hyku adapter not configured")
