"""openstatus integration for OKTIMAS.

openstatus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openstatushq/openstatus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSTATUS_URL',)
_OPENSTATUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSTATUS_ENDPOINT = _val
        break
_OPENSTATUS_AVAILABLE = bool(_OPENSTATUS_ENDPOINT)
_OPENSTATUS_IMPORT_ERROR = None if _OPENSTATUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openstatus adapter"
)


_logger = logging.getLogger("oktimas.openstatus")


def is_openstatus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSTATUS_AVAILABLE


def openstatus_memory_add(text: str, namespace: str = "openstatus") -> str:
    """Store a note in the OKTIMAS memory layer under the openstatus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openstatus_memory_search(query: str, namespace: str = "openstatus", k: int = 3) -> list:
    """Search OKTIMAS memory for openstatus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openstatus_get_info() -> dict:
    """Return openstatus integration info for discovery/registry."""
    return {
        "name": "openstatus",
        "repo": "https://github.com/openstatushq/openstatus",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSTATUS_AVAILABLE,
        "load_error": _OPENSTATUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openstatus_available",
            "openstatus_memory_add",
            "openstatus_memory_search",
        ],
    }


__all__ = [
    "is_openstatus_available",
    "openstatus_memory_add",
    "openstatus_memory_search",
    "openstatus_get_info",
]

if _OPENSTATUS_AVAILABLE:
    _logger.info("openstatus adapter configured")
else:
    _logger.debug("openstatus adapter not configured")
