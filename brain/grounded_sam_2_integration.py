"""Grounded-SAM-2 integration for OKTIMAS.

Grounded-SAM-2 (unverified) [74] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IDEA-Research/Grounded-SAM-2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROUNDED_SAM_2_URL',)
_GROUNDED_SAM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROUNDED_SAM_2_ENDPOINT = _val
        break
_GROUNDED_SAM_2_AVAILABLE = bool(_GROUNDED_SAM_2_ENDPOINT)
_GROUNDED_SAM_2_IMPORT_ERROR = None if _GROUNDED_SAM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grounded-SAM-2 adapter"
)


_logger = logging.getLogger("oktimas.grounded_sam_2")


def is_grounded_sam_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROUNDED_SAM_2_AVAILABLE


def grounded_sam_2_memory_add(text: str, namespace: str = "grounded_sam_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Grounded-SAM-2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grounded_sam_2_memory_search(query: str, namespace: str = "grounded_sam_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Grounded-SAM-2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grounded_sam_2_get_info() -> dict:
    """Return Grounded-SAM-2 integration info for discovery/registry."""
    return {
        "name": "Grounded-SAM-2",
        "repo": "https://github.com/IDEA-Research/Grounded-SAM-2",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROUNDED_SAM_2_AVAILABLE,
        "load_error": _GROUNDED_SAM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grounded_sam_2_available",
            "grounded_sam_2_memory_add",
            "grounded_sam_2_memory_search",
        ],
    }


__all__ = [
    "is_grounded_sam_2_available",
    "grounded_sam_2_memory_add",
    "grounded_sam_2_memory_search",
    "grounded_sam_2_get_info",
]

if _GROUNDED_SAM_2_AVAILABLE:
    _logger.info("Grounded-SAM-2 adapter configured")
else:
    _logger.debug("Grounded-SAM-2 adapter not configured")
