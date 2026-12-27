"""CUTLASS integration for OKTIMAS.

CUTLASS (BSD-3-Clause) [B163] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/cutlass

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUTLASS_DIR',)
_CUTLASS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUTLASS_ENDPOINT = _val
        break
_CUTLASS_AVAILABLE = bool(_CUTLASS_ENDPOINT)
_CUTLASS_IMPORT_ERROR = None if _CUTLASS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CUTLASS adapter"
)


_logger = logging.getLogger("oktimas.cutlass")


def is_cutlass_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUTLASS_AVAILABLE


def cutlass_memory_add(text: str, namespace: str = "cutlass") -> str:
    """Store a note in the OKTIMAS memory layer under the CUTLASS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cutlass_memory_search(query: str, namespace: str = "cutlass", k: int = 3) -> list:
    """Search OKTIMAS memory for CUTLASS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cutlass_get_info() -> dict:
    """Return CUTLASS integration info for discovery/registry."""
    return {
        "name": "CUTLASS",
        "repo": "https://github.com/NVIDIA/cutlass",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _CUTLASS_AVAILABLE,
        "load_error": _CUTLASS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cutlass_available",
            "cutlass_memory_add",
            "cutlass_memory_search",
        ],
    }


__all__ = [
    "is_cutlass_available",
    "cutlass_memory_add",
    "cutlass_memory_search",
    "cutlass_get_info",
]

if _CUTLASS_AVAILABLE:
    _logger.info("CUTLASS adapter configured")
else:
    _logger.debug("CUTLASS adapter not configured")
