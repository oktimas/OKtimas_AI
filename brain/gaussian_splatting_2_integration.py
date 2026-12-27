"""graphdeco-inria/gaussian-splatting integration for OKTIMAS.

graphdeco-inria/gaussian-splatting (unverified) [1274] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/graphdeco-inria/gaussian-splatting

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GAUSSIAN_SPLATTING_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GAUSSIAN_SPLATTING_2_ENDPOINT = _val
        break
_GAUSSIAN_SPLATTING_2_AVAILABLE = bool(_GAUSSIAN_SPLATTING_2_ENDPOINT)
_GAUSSIAN_SPLATTING_2_IMPORT_ERROR = None if _GAUSSIAN_SPLATTING_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the graphdeco-inria/gaussian-splatting adapter"
)


_logger = logging.getLogger("oktimas.gaussian_splatting_2")


def is_gaussian_splatting_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GAUSSIAN_SPLATTING_2_AVAILABLE


def gaussian_splatting_2_memory_add(text: str, namespace: str = "gaussian_splatting_2") -> str:
    """Store a note in the OKTIMAS memory layer under the graphdeco-inria/gaussian-splatting namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gaussian_splatting_2_memory_search(query: str, namespace: str = "gaussian_splatting_2", k: int = 3) -> list:
    """Search OKTIMAS memory for graphdeco-inria/gaussian-splatting notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gaussian_splatting_2_get_info() -> dict:
    """Return graphdeco-inria/gaussian-splatting integration info for discovery/registry."""
    return {
        "name": "graphdeco-inria/gaussian-splatting",
        "repo": "https://github.com/graphdeco-inria/gaussian-splatting",
        "license": "unverified",
        "kind": "adapter",
        "available": _GAUSSIAN_SPLATTING_2_AVAILABLE,
        "load_error": _GAUSSIAN_SPLATTING_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gaussian_splatting_2_available",
            "gaussian_splatting_2_memory_add",
            "gaussian_splatting_2_memory_search",
        ],
    }


__all__ = [
    "is_gaussian_splatting_2_available",
    "gaussian_splatting_2_memory_add",
    "gaussian_splatting_2_memory_search",
    "gaussian_splatting_2_get_info",
]

if _GAUSSIAN_SPLATTING_2_AVAILABLE:
    _logger.info("graphdeco-inria/gaussian-splatting adapter configured")
else:
    _logger.debug("graphdeco-inria/gaussian-splatting adapter not configured")
