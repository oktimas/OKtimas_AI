"""locally-uncensored integration for OKTIMAS.

locally-uncensored (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/purpledoubled/locally-uncensored

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOCALLY_UNCENSORED_URL',)
_LOCALLY_UNCENSORED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCALLY_UNCENSORED_ENDPOINT = _val
        break
_LOCALLY_UNCENSORED_AVAILABLE = bool(_LOCALLY_UNCENSORED_ENDPOINT)
_LOCALLY_UNCENSORED_IMPORT_ERROR = None if _LOCALLY_UNCENSORED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the locally-uncensored adapter"
)


_logger = logging.getLogger("oktimas.locally_uncensored")


def is_locally_uncensored_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCALLY_UNCENSORED_AVAILABLE


def locally_uncensored_memory_add(text: str, namespace: str = "locally_uncensored") -> str:
    """Store a note in the OKTIMAS memory layer under the locally-uncensored namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def locally_uncensored_memory_search(query: str, namespace: str = "locally_uncensored", k: int = 3) -> list:
    """Search OKTIMAS memory for locally-uncensored notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def locally_uncensored_get_info() -> dict:
    """Return locally-uncensored integration info for discovery/registry."""
    return {
        "name": "locally-uncensored",
        "repo": "https://github.com/purpledoubled/locally-uncensored",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOCALLY_UNCENSORED_AVAILABLE,
        "load_error": _LOCALLY_UNCENSORED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_locally_uncensored_available",
            "locally_uncensored_memory_add",
            "locally_uncensored_memory_search",
        ],
    }


__all__ = [
    "is_locally_uncensored_available",
    "locally_uncensored_memory_add",
    "locally_uncensored_memory_search",
    "locally_uncensored_get_info",
]

if _LOCALLY_UNCENSORED_AVAILABLE:
    _logger.info("locally-uncensored adapter configured")
else:
    _logger.debug("locally-uncensored adapter not configured")
