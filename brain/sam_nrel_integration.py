"""SAM (NREL) integration for OKTIMAS.

SAM (NREL) (BSD-3-Clause) [319] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NREL/SAM

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAM_DIR',)
_SAM_NREL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAM_NREL_ENDPOINT = _val
        break
_SAM_NREL_AVAILABLE = bool(_SAM_NREL_ENDPOINT)
_SAM_NREL_IMPORT_ERROR = None if _SAM_NREL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SAM (NREL) adapter"
)


_logger = logging.getLogger("oktimas.sam_nrel")


def is_sam_nrel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAM_NREL_AVAILABLE


def sam_nrel_memory_add(text: str, namespace: str = "sam_nrel") -> str:
    """Store a note in the OKTIMAS memory layer under the SAM (NREL) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sam_nrel_memory_search(query: str, namespace: str = "sam_nrel", k: int = 3) -> list:
    """Search OKTIMAS memory for SAM (NREL) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sam_nrel_get_info() -> dict:
    """Return SAM (NREL) integration info for discovery/registry."""
    return {
        "name": "SAM (NREL)",
        "repo": "https://github.com/NREL/SAM",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _SAM_NREL_AVAILABLE,
        "load_error": _SAM_NREL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sam_nrel_available",
            "sam_nrel_memory_add",
            "sam_nrel_memory_search",
        ],
    }


__all__ = [
    "is_sam_nrel_available",
    "sam_nrel_memory_add",
    "sam_nrel_memory_search",
    "sam_nrel_get_info",
]

if _SAM_NREL_AVAILABLE:
    _logger.info("SAM (NREL) adapter configured")
else:
    _logger.debug("SAM (NREL) adapter not configured")
