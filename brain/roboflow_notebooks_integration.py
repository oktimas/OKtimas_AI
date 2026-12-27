"""Roboflow Notebooks integration for OKTIMAS.

Roboflow Notebooks (unverified) [119] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roboflow/notebooks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOFLOW_NOTEBOOKS_URL',)
_ROBOFLOW_NOTEBOOKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOFLOW_NOTEBOOKS_ENDPOINT = _val
        break
_ROBOFLOW_NOTEBOOKS_AVAILABLE = bool(_ROBOFLOW_NOTEBOOKS_ENDPOINT)
_ROBOFLOW_NOTEBOOKS_IMPORT_ERROR = None if _ROBOFLOW_NOTEBOOKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Roboflow Notebooks adapter"
)


_logger = logging.getLogger("oktimas.roboflow_notebooks")


def is_roboflow_notebooks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOFLOW_NOTEBOOKS_AVAILABLE


def roboflow_notebooks_memory_add(text: str, namespace: str = "roboflow_notebooks") -> str:
    """Store a note in the OKTIMAS memory layer under the Roboflow Notebooks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roboflow_notebooks_memory_search(query: str, namespace: str = "roboflow_notebooks", k: int = 3) -> list:
    """Search OKTIMAS memory for Roboflow Notebooks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roboflow_notebooks_get_info() -> dict:
    """Return Roboflow Notebooks integration info for discovery/registry."""
    return {
        "name": "Roboflow Notebooks",
        "repo": "https://github.com/roboflow/notebooks",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOFLOW_NOTEBOOKS_AVAILABLE,
        "load_error": _ROBOFLOW_NOTEBOOKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roboflow_notebooks_available",
            "roboflow_notebooks_memory_add",
            "roboflow_notebooks_memory_search",
        ],
    }


__all__ = [
    "is_roboflow_notebooks_available",
    "roboflow_notebooks_memory_add",
    "roboflow_notebooks_memory_search",
    "roboflow_notebooks_get_info",
]

if _ROBOFLOW_NOTEBOOKS_AVAILABLE:
    _logger.info("Roboflow Notebooks adapter configured")
else:
    _logger.debug("Roboflow Notebooks adapter not configured")
