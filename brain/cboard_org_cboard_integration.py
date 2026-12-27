"""cboard-org/cboard integration for OKTIMAS.

cboard-org/cboard (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cboard-org/cboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CBOARD_ORG_CBOARD_URL',)
_CBOARD_ORG_CBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CBOARD_ORG_CBOARD_ENDPOINT = _val
        break
_CBOARD_ORG_CBOARD_AVAILABLE = bool(_CBOARD_ORG_CBOARD_ENDPOINT)
_CBOARD_ORG_CBOARD_IMPORT_ERROR = None if _CBOARD_ORG_CBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cboard-org/cboard adapter"
)


_logger = logging.getLogger("oktimas.cboard_org_cboard")


def is_cboard_org_cboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CBOARD_ORG_CBOARD_AVAILABLE


def cboard_org_cboard_memory_add(text: str, namespace: str = "cboard_org_cboard") -> str:
    """Store a note in the OKTIMAS memory layer under the cboard-org/cboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cboard_org_cboard_memory_search(query: str, namespace: str = "cboard_org_cboard", k: int = 3) -> list:
    """Search OKTIMAS memory for cboard-org/cboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cboard_org_cboard_get_info() -> dict:
    """Return cboard-org/cboard integration info for discovery/registry."""
    return {
        "name": "cboard-org/cboard",
        "repo": "https://github.com/cboard-org/cboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _CBOARD_ORG_CBOARD_AVAILABLE,
        "load_error": _CBOARD_ORG_CBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cboard_org_cboard_available",
            "cboard_org_cboard_memory_add",
            "cboard_org_cboard_memory_search",
        ],
    }


__all__ = [
    "is_cboard_org_cboard_available",
    "cboard_org_cboard_memory_add",
    "cboard_org_cboard_memory_search",
    "cboard_org_cboard_get_info",
]

if _CBOARD_ORG_CBOARD_AVAILABLE:
    _logger.info("cboard-org/cboard adapter configured")
else:
    _logger.debug("cboard-org/cboard adapter not configured")
