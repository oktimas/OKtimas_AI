"""omnigent integration for OKTIMAS.

omnigent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/omnigent-ai/omnigent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMNIGENT_URL',)
_OMNIGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIGENT_ENDPOINT = _val
        break
_OMNIGENT_AVAILABLE = bool(_OMNIGENT_ENDPOINT)
_OMNIGENT_IMPORT_ERROR = None if _OMNIGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the omnigent adapter"
)


_logger = logging.getLogger("oktimas.omnigent")


def is_omnigent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIGENT_AVAILABLE


def omnigent_memory_add(text: str, namespace: str = "omnigent") -> str:
    """Store a note in the OKTIMAS memory layer under the omnigent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omnigent_memory_search(query: str, namespace: str = "omnigent", k: int = 3) -> list:
    """Search OKTIMAS memory for omnigent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omnigent_get_info() -> dict:
    """Return omnigent integration info for discovery/registry."""
    return {
        "name": "omnigent",
        "repo": "https://github.com/omnigent-ai/omnigent",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMNIGENT_AVAILABLE,
        "load_error": _OMNIGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omnigent_available",
            "omnigent_memory_add",
            "omnigent_memory_search",
        ],
    }


__all__ = [
    "is_omnigent_available",
    "omnigent_memory_add",
    "omnigent_memory_search",
    "omnigent_get_info",
]

if _OMNIGENT_AVAILABLE:
    _logger.info("omnigent adapter configured")
else:
    _logger.debug("omnigent adapter not configured")
