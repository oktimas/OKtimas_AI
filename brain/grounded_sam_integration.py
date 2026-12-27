"""Grounded-SAM integration for OKTIMAS.

Grounded-SAM (unverified) [73] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IDEA-Research/Grounded-Segment-Anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROUNDED_SAM_URL',)
_GROUNDED_SAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROUNDED_SAM_ENDPOINT = _val
        break
_GROUNDED_SAM_AVAILABLE = bool(_GROUNDED_SAM_ENDPOINT)
_GROUNDED_SAM_IMPORT_ERROR = None if _GROUNDED_SAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grounded-SAM adapter"
)


_logger = logging.getLogger("oktimas.grounded_sam")


def is_grounded_sam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROUNDED_SAM_AVAILABLE


def grounded_sam_memory_add(text: str, namespace: str = "grounded_sam") -> str:
    """Store a note in the OKTIMAS memory layer under the Grounded-SAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grounded_sam_memory_search(query: str, namespace: str = "grounded_sam", k: int = 3) -> list:
    """Search OKTIMAS memory for Grounded-SAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grounded_sam_get_info() -> dict:
    """Return Grounded-SAM integration info for discovery/registry."""
    return {
        "name": "Grounded-SAM",
        "repo": "https://github.com/IDEA-Research/Grounded-Segment-Anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROUNDED_SAM_AVAILABLE,
        "load_error": _GROUNDED_SAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grounded_sam_available",
            "grounded_sam_memory_add",
            "grounded_sam_memory_search",
        ],
    }


__all__ = [
    "is_grounded_sam_available",
    "grounded_sam_memory_add",
    "grounded_sam_memory_search",
    "grounded_sam_get_info",
]

if _GROUNDED_SAM_AVAILABLE:
    _logger.info("Grounded-SAM adapter configured")
else:
    _logger.debug("Grounded-SAM adapter not configured")
