"""SoftFever/OrcaSlicer integration for OKTIMAS.

SoftFever/OrcaSlicer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SoftFever/OrcaSlicer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOFTFEVER_ORCASLICER_URL',)
_SOFTFEVER_ORCASLICER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOFTFEVER_ORCASLICER_ENDPOINT = _val
        break
_SOFTFEVER_ORCASLICER_AVAILABLE = bool(_SOFTFEVER_ORCASLICER_ENDPOINT)
_SOFTFEVER_ORCASLICER_IMPORT_ERROR = None if _SOFTFEVER_ORCASLICER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SoftFever/OrcaSlicer adapter"
)


_logger = logging.getLogger("oktimas.softfever_orcaslicer")


def is_softfever_orcaslicer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOFTFEVER_ORCASLICER_AVAILABLE


def softfever_orcaslicer_memory_add(text: str, namespace: str = "softfever_orcaslicer") -> str:
    """Store a note in the OKTIMAS memory layer under the SoftFever/OrcaSlicer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def softfever_orcaslicer_memory_search(query: str, namespace: str = "softfever_orcaslicer", k: int = 3) -> list:
    """Search OKTIMAS memory for SoftFever/OrcaSlicer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def softfever_orcaslicer_get_info() -> dict:
    """Return SoftFever/OrcaSlicer integration info for discovery/registry."""
    return {
        "name": "SoftFever/OrcaSlicer",
        "repo": "https://github.com/SoftFever/OrcaSlicer",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOFTFEVER_ORCASLICER_AVAILABLE,
        "load_error": _SOFTFEVER_ORCASLICER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_softfever_orcaslicer_available",
            "softfever_orcaslicer_memory_add",
            "softfever_orcaslicer_memory_search",
        ],
    }


__all__ = [
    "is_softfever_orcaslicer_available",
    "softfever_orcaslicer_memory_add",
    "softfever_orcaslicer_memory_search",
    "softfever_orcaslicer_get_info",
]

if _SOFTFEVER_ORCASLICER_AVAILABLE:
    _logger.info("SoftFever/OrcaSlicer adapter configured")
else:
    _logger.debug("SoftFever/OrcaSlicer adapter not configured")
