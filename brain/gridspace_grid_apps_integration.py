"""GridSpace/grid-apps integration for OKTIMAS.

GridSpace/grid-apps (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gridspace/grid-apps

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRIDSPACE_GRID_APPS_URL',)
_GRIDSPACE_GRID_APPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRIDSPACE_GRID_APPS_ENDPOINT = _val
        break
_GRIDSPACE_GRID_APPS_AVAILABLE = bool(_GRIDSPACE_GRID_APPS_ENDPOINT)
_GRIDSPACE_GRID_APPS_IMPORT_ERROR = None if _GRIDSPACE_GRID_APPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GridSpace/grid-apps adapter"
)


_logger = logging.getLogger("oktimas.gridspace_grid_apps")


def is_gridspace_grid_apps_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRIDSPACE_GRID_APPS_AVAILABLE


def gridspace_grid_apps_memory_add(text: str, namespace: str = "gridspace_grid_apps") -> str:
    """Store a note in the OKTIMAS memory layer under the GridSpace/grid-apps namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gridspace_grid_apps_memory_search(query: str, namespace: str = "gridspace_grid_apps", k: int = 3) -> list:
    """Search OKTIMAS memory for GridSpace/grid-apps notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gridspace_grid_apps_get_info() -> dict:
    """Return GridSpace/grid-apps integration info for discovery/registry."""
    return {
        "name": "GridSpace/grid-apps",
        "repo": "https://github.com/gridspace/grid-apps",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRIDSPACE_GRID_APPS_AVAILABLE,
        "load_error": _GRIDSPACE_GRID_APPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gridspace_grid_apps_available",
            "gridspace_grid_apps_memory_add",
            "gridspace_grid_apps_memory_search",
        ],
    }


__all__ = [
    "is_gridspace_grid_apps_available",
    "gridspace_grid_apps_memory_add",
    "gridspace_grid_apps_memory_search",
    "gridspace_grid_apps_get_info",
]

if _GRIDSPACE_GRID_APPS_AVAILABLE:
    _logger.info("GridSpace/grid-apps adapter configured")
else:
    _logger.debug("GridSpace/grid-apps adapter not configured")
