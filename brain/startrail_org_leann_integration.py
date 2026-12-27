"""LEANN integration for OKTIMAS.

LEANN (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/startrail-org/leann

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STARTRAIL_ORG_LEANN_URL',)
_STARTRAIL_ORG_LEANN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STARTRAIL_ORG_LEANN_ENDPOINT = _val
        break
_STARTRAIL_ORG_LEANN_AVAILABLE = bool(_STARTRAIL_ORG_LEANN_ENDPOINT)
_STARTRAIL_ORG_LEANN_IMPORT_ERROR = None if _STARTRAIL_ORG_LEANN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LEANN adapter"
)


_logger = logging.getLogger("oktimas.startrail_org_leann")


def is_startrail_org_leann_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STARTRAIL_ORG_LEANN_AVAILABLE


def startrail_org_leann_memory_add(text: str, namespace: str = "startrail_org_leann") -> str:
    """Store a note in the OKTIMAS memory layer under the LEANN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def startrail_org_leann_memory_search(query: str, namespace: str = "startrail_org_leann", k: int = 3) -> list:
    """Search OKTIMAS memory for LEANN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def startrail_org_leann_get_info() -> dict:
    """Return LEANN integration info for discovery/registry."""
    return {
        "name": "LEANN",
        "repo": "https://github.com/startrail-org/leann",
        "license": "MIT",
        "kind": "adapter",
        "available": _STARTRAIL_ORG_LEANN_AVAILABLE,
        "load_error": _STARTRAIL_ORG_LEANN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_startrail_org_leann_available",
            "startrail_org_leann_memory_add",
            "startrail_org_leann_memory_search",
        ],
    }


__all__ = [
    "is_startrail_org_leann_available",
    "startrail_org_leann_memory_add",
    "startrail_org_leann_memory_search",
    "startrail_org_leann_get_info",
]

if _STARTRAIL_ORG_LEANN_AVAILABLE:
    _logger.info("LEANN adapter configured")
else:
    _logger.debug("LEANN adapter not configured")
