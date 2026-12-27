"""scikit-fem/scikit-fem integration for OKTIMAS.

scikit-fem/scikit-fem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scikit-fem/scikit-fem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCIKIT_FEM_SCIKIT_FEM_URL',)
_SCIKIT_FEM_SCIKIT_FEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCIKIT_FEM_SCIKIT_FEM_ENDPOINT = _val
        break
_SCIKIT_FEM_SCIKIT_FEM_AVAILABLE = bool(_SCIKIT_FEM_SCIKIT_FEM_ENDPOINT)
_SCIKIT_FEM_SCIKIT_FEM_IMPORT_ERROR = None if _SCIKIT_FEM_SCIKIT_FEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scikit-fem/scikit-fem adapter"
)


_logger = logging.getLogger("oktimas.scikit_fem_scikit_fem")


def is_scikit_fem_scikit_fem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCIKIT_FEM_SCIKIT_FEM_AVAILABLE


def scikit_fem_scikit_fem_memory_add(text: str, namespace: str = "scikit_fem_scikit_fem") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-fem/scikit-fem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_fem_scikit_fem_memory_search(query: str, namespace: str = "scikit_fem_scikit_fem", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-fem/scikit-fem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_fem_scikit_fem_get_info() -> dict:
    """Return scikit-fem/scikit-fem integration info for discovery/registry."""
    return {
        "name": "scikit-fem/scikit-fem",
        "repo": "https://github.com/scikit-fem/scikit-fem",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCIKIT_FEM_SCIKIT_FEM_AVAILABLE,
        "load_error": _SCIKIT_FEM_SCIKIT_FEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scikit_fem_scikit_fem_available",
            "scikit_fem_scikit_fem_memory_add",
            "scikit_fem_scikit_fem_memory_search",
        ],
    }


__all__ = [
    "is_scikit_fem_scikit_fem_available",
    "scikit_fem_scikit_fem_memory_add",
    "scikit_fem_scikit_fem_memory_search",
    "scikit_fem_scikit_fem_get_info",
]

if _SCIKIT_FEM_SCIKIT_FEM_AVAILABLE:
    _logger.info("scikit-fem/scikit-fem adapter configured")
else:
    _logger.debug("scikit-fem/scikit-fem adapter not configured")
