"""openTCS/opentcs integration for OKTIMAS.

openTCS/opentcs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openTCS/opentcs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENTCS_OPENTCS_URL',)
_OPENTCS_OPENTCS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTCS_OPENTCS_ENDPOINT = _val
        break
_OPENTCS_OPENTCS_AVAILABLE = bool(_OPENTCS_OPENTCS_ENDPOINT)
_OPENTCS_OPENTCS_IMPORT_ERROR = None if _OPENTCS_OPENTCS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openTCS/opentcs adapter"
)


_logger = logging.getLogger("oktimas.opentcs_opentcs")


def is_opentcs_opentcs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTCS_OPENTCS_AVAILABLE


def opentcs_opentcs_memory_add(text: str, namespace: str = "opentcs_opentcs") -> str:
    """Store a note in the OKTIMAS memory layer under the openTCS/opentcs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentcs_opentcs_memory_search(query: str, namespace: str = "opentcs_opentcs", k: int = 3) -> list:
    """Search OKTIMAS memory for openTCS/opentcs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentcs_opentcs_get_info() -> dict:
    """Return openTCS/opentcs integration info for discovery/registry."""
    return {
        "name": "openTCS/opentcs",
        "repo": "https://github.com/openTCS/opentcs",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTCS_OPENTCS_AVAILABLE,
        "load_error": _OPENTCS_OPENTCS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentcs_opentcs_available",
            "opentcs_opentcs_memory_add",
            "opentcs_opentcs_memory_search",
        ],
    }


__all__ = [
    "is_opentcs_opentcs_available",
    "opentcs_opentcs_memory_add",
    "opentcs_opentcs_memory_search",
    "opentcs_opentcs_get_info",
]

if _OPENTCS_OPENTCS_AVAILABLE:
    _logger.info("openTCS/opentcs adapter configured")
else:
    _logger.debug("openTCS/opentcs adapter not configured")
