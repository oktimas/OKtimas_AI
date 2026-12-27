"""artemis integration for OKTIMAS.

artemis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/artemis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARTEMIS_URL',)
_ARTEMIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARTEMIS_ENDPOINT = _val
        break
_ARTEMIS_AVAILABLE = bool(_ARTEMIS_ENDPOINT)
_ARTEMIS_IMPORT_ERROR = None if _ARTEMIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the artemis adapter"
)


_logger = logging.getLogger("oktimas.artemis")


def is_artemis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARTEMIS_AVAILABLE


def artemis_memory_add(text: str, namespace: str = "artemis") -> str:
    """Store a note in the OKTIMAS memory layer under the artemis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def artemis_memory_search(query: str, namespace: str = "artemis", k: int = 3) -> list:
    """Search OKTIMAS memory for artemis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def artemis_get_info() -> dict:
    """Return artemis integration info for discovery/registry."""
    return {
        "name": "artemis",
        "repo": "https://github.com/google/artemis",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARTEMIS_AVAILABLE,
        "load_error": _ARTEMIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_artemis_available",
            "artemis_memory_add",
            "artemis_memory_search",
        ],
    }


__all__ = [
    "is_artemis_available",
    "artemis_memory_add",
    "artemis_memory_search",
    "artemis_get_info",
]

if _ARTEMIS_AVAILABLE:
    _logger.info("artemis adapter configured")
else:
    _logger.debug("artemis adapter not configured")
