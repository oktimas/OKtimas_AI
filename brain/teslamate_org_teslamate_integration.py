"""teslamate-org/teslamate integration for OKTIMAS.

teslamate-org/teslamate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/teslamate-org/teslamate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TESLAMATE_ORG_TESLAMATE_URL',)
_TESLAMATE_ORG_TESLAMATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TESLAMATE_ORG_TESLAMATE_ENDPOINT = _val
        break
_TESLAMATE_ORG_TESLAMATE_AVAILABLE = bool(_TESLAMATE_ORG_TESLAMATE_ENDPOINT)
_TESLAMATE_ORG_TESLAMATE_IMPORT_ERROR = None if _TESLAMATE_ORG_TESLAMATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the teslamate-org/teslamate adapter"
)


_logger = logging.getLogger("oktimas.teslamate_org_teslamate")


def is_teslamate_org_teslamate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TESLAMATE_ORG_TESLAMATE_AVAILABLE


def teslamate_org_teslamate_memory_add(text: str, namespace: str = "teslamate_org_teslamate") -> str:
    """Store a note in the OKTIMAS memory layer under the teslamate-org/teslamate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def teslamate_org_teslamate_memory_search(query: str, namespace: str = "teslamate_org_teslamate", k: int = 3) -> list:
    """Search OKTIMAS memory for teslamate-org/teslamate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def teslamate_org_teslamate_get_info() -> dict:
    """Return teslamate-org/teslamate integration info for discovery/registry."""
    return {
        "name": "teslamate-org/teslamate",
        "repo": "https://github.com/teslamate-org/teslamate",
        "license": "unverified",
        "kind": "adapter",
        "available": _TESLAMATE_ORG_TESLAMATE_AVAILABLE,
        "load_error": _TESLAMATE_ORG_TESLAMATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_teslamate_org_teslamate_available",
            "teslamate_org_teslamate_memory_add",
            "teslamate_org_teslamate_memory_search",
        ],
    }


__all__ = [
    "is_teslamate_org_teslamate_available",
    "teslamate_org_teslamate_memory_add",
    "teslamate_org_teslamate_memory_search",
    "teslamate_org_teslamate_get_info",
]

if _TESLAMATE_ORG_TESLAMATE_AVAILABLE:
    _logger.info("teslamate-org/teslamate adapter configured")
else:
    _logger.debug("teslamate-org/teslamate adapter not configured")
