"""OpenSTEF/openstef integration for OKTIMAS.

OpenSTEF/openstef (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSTEF/openstef

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSTEF_OPENSTEF_URL',)
_OPENSTEF_OPENSTEF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSTEF_OPENSTEF_ENDPOINT = _val
        break
_OPENSTEF_OPENSTEF_AVAILABLE = bool(_OPENSTEF_OPENSTEF_ENDPOINT)
_OPENSTEF_OPENSTEF_IMPORT_ERROR = None if _OPENSTEF_OPENSTEF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSTEF/openstef adapter"
)


_logger = logging.getLogger("oktimas.openstef_openstef")


def is_openstef_openstef_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSTEF_OPENSTEF_AVAILABLE


def openstef_openstef_memory_add(text: str, namespace: str = "openstef_openstef") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSTEF/openstef namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openstef_openstef_memory_search(query: str, namespace: str = "openstef_openstef", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSTEF/openstef notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openstef_openstef_get_info() -> dict:
    """Return OpenSTEF/openstef integration info for discovery/registry."""
    return {
        "name": "OpenSTEF/openstef",
        "repo": "https://github.com/OpenSTEF/openstef",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSTEF_OPENSTEF_AVAILABLE,
        "load_error": _OPENSTEF_OPENSTEF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openstef_openstef_available",
            "openstef_openstef_memory_add",
            "openstef_openstef_memory_search",
        ],
    }


__all__ = [
    "is_openstef_openstef_available",
    "openstef_openstef_memory_add",
    "openstef_openstef_memory_search",
    "openstef_openstef_get_info",
]

if _OPENSTEF_OPENSTEF_AVAILABLE:
    _logger.info("OpenSTEF/openstef adapter configured")
else:
    _logger.debug("OpenSTEF/openstef adapter not configured")
