"""OpenStudio integration for OKTIMAS.

OpenStudio (Apache-2.0) [318] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NREL/OpenStudio

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSTUDIO_DIR',)
_OPENSTUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSTUDIO_ENDPOINT = _val
        break
_OPENSTUDIO_AVAILABLE = bool(_OPENSTUDIO_ENDPOINT)
_OPENSTUDIO_IMPORT_ERROR = None if _OPENSTUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenStudio adapter"
)


_logger = logging.getLogger("oktimas.openstudio")


def is_openstudio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSTUDIO_AVAILABLE


def openstudio_memory_add(text: str, namespace: str = "openstudio") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenStudio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openstudio_memory_search(query: str, namespace: str = "openstudio", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenStudio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openstudio_get_info() -> dict:
    """Return OpenStudio integration info for discovery/registry."""
    return {
        "name": "OpenStudio",
        "repo": "https://github.com/NREL/OpenStudio",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENSTUDIO_AVAILABLE,
        "load_error": _OPENSTUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openstudio_available",
            "openstudio_memory_add",
            "openstudio_memory_search",
        ],
    }


__all__ = [
    "is_openstudio_available",
    "openstudio_memory_add",
    "openstudio_memory_search",
    "openstudio_get_info",
]

if _OPENSTUDIO_AVAILABLE:
    _logger.info("OpenStudio adapter configured")
else:
    _logger.debug("OpenStudio adapter not configured")
