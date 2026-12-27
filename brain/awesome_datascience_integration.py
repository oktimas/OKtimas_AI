"""awesome-datascience integration for OKTIMAS.

awesome-datascience (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/academic/awesome-datascience

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_DATASCIENCE_URL',)
_AWESOME_DATASCIENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_DATASCIENCE_ENDPOINT = _val
        break
_AWESOME_DATASCIENCE_AVAILABLE = bool(_AWESOME_DATASCIENCE_ENDPOINT)
_AWESOME_DATASCIENCE_IMPORT_ERROR = None if _AWESOME_DATASCIENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-datascience adapter"
)


_logger = logging.getLogger("oktimas.awesome_datascience")


def is_awesome_datascience_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_DATASCIENCE_AVAILABLE


def awesome_datascience_memory_add(text: str, namespace: str = "awesome_datascience") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-datascience namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_datascience_memory_search(query: str, namespace: str = "awesome_datascience", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-datascience notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_datascience_get_info() -> dict:
    """Return awesome-datascience integration info for discovery/registry."""
    return {
        "name": "awesome-datascience",
        "repo": "https://github.com/academic/awesome-datascience",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_DATASCIENCE_AVAILABLE,
        "load_error": _AWESOME_DATASCIENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_datascience_available",
            "awesome_datascience_memory_add",
            "awesome_datascience_memory_search",
        ],
    }


__all__ = [
    "is_awesome_datascience_available",
    "awesome_datascience_memory_add",
    "awesome_datascience_memory_search",
    "awesome_datascience_get_info",
]

if _AWESOME_DATASCIENCE_AVAILABLE:
    _logger.info("awesome-datascience adapter configured")
else:
    _logger.debug("awesome-datascience adapter not configured")
