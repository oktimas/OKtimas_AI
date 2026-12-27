"""projecthamster/hamster integration for OKTIMAS.

projecthamster/hamster (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/projecthamster/hamster

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROJECTHAMSTER_HAMSTER_URL',)
_PROJECTHAMSTER_HAMSTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJECTHAMSTER_HAMSTER_ENDPOINT = _val
        break
_PROJECTHAMSTER_HAMSTER_AVAILABLE = bool(_PROJECTHAMSTER_HAMSTER_ENDPOINT)
_PROJECTHAMSTER_HAMSTER_IMPORT_ERROR = None if _PROJECTHAMSTER_HAMSTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the projecthamster/hamster adapter"
)


_logger = logging.getLogger("oktimas.projecthamster_hamster")


def is_projecthamster_hamster_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJECTHAMSTER_HAMSTER_AVAILABLE


def projecthamster_hamster_memory_add(text: str, namespace: str = "projecthamster_hamster") -> str:
    """Store a note in the OKTIMAS memory layer under the projecthamster/hamster namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def projecthamster_hamster_memory_search(query: str, namespace: str = "projecthamster_hamster", k: int = 3) -> list:
    """Search OKTIMAS memory for projecthamster/hamster notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def projecthamster_hamster_get_info() -> dict:
    """Return projecthamster/hamster integration info for discovery/registry."""
    return {
        "name": "projecthamster/hamster",
        "repo": "https://github.com/projecthamster/hamster",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJECTHAMSTER_HAMSTER_AVAILABLE,
        "load_error": _PROJECTHAMSTER_HAMSTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_projecthamster_hamster_available",
            "projecthamster_hamster_memory_add",
            "projecthamster_hamster_memory_search",
        ],
    }


__all__ = [
    "is_projecthamster_hamster_available",
    "projecthamster_hamster_memory_add",
    "projecthamster_hamster_memory_search",
    "projecthamster_hamster_get_info",
]

if _PROJECTHAMSTER_HAMSTER_AVAILABLE:
    _logger.info("projecthamster/hamster adapter configured")
else:
    _logger.debug("projecthamster/hamster adapter not configured")
