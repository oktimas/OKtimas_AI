"""mercator-ocean/copernicus-marine-toolbox integration for OKTIMAS.

mercator-ocean/copernicus-marine-toolbox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mercator-ocean/copernicus-marine-toolbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_URL',)
_MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_ENDPOINT = _val
        break
_MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_AVAILABLE = bool(_MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_ENDPOINT)
_MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_IMPORT_ERROR = None if _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mercator-ocean/copernicus-marine-toolbox adapter"
)


_logger = logging.getLogger("oktimas.mercator_ocean_copernicus_marine_toolbox")


def is_mercator_ocean_copernicus_marine_toolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_AVAILABLE


def mercator_ocean_copernicus_marine_toolbox_memory_add(text: str, namespace: str = "mercator_ocean_copernicus_marine_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the mercator-ocean/copernicus-marine-toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mercator_ocean_copernicus_marine_toolbox_memory_search(query: str, namespace: str = "mercator_ocean_copernicus_marine_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for mercator-ocean/copernicus-marine-toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mercator_ocean_copernicus_marine_toolbox_get_info() -> dict:
    """Return mercator-ocean/copernicus-marine-toolbox integration info for discovery/registry."""
    return {
        "name": "mercator-ocean/copernicus-marine-toolbox",
        "repo": "https://github.com/mercator-ocean/copernicus-marine-toolbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_AVAILABLE,
        "load_error": _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mercator_ocean_copernicus_marine_toolbox_available",
            "mercator_ocean_copernicus_marine_toolbox_memory_add",
            "mercator_ocean_copernicus_marine_toolbox_memory_search",
        ],
    }


__all__ = [
    "is_mercator_ocean_copernicus_marine_toolbox_available",
    "mercator_ocean_copernicus_marine_toolbox_memory_add",
    "mercator_ocean_copernicus_marine_toolbox_memory_search",
    "mercator_ocean_copernicus_marine_toolbox_get_info",
]

if _MERCATOR_OCEAN_COPERNICUS_MARINE_TOOLBOX_AVAILABLE:
    _logger.info("mercator-ocean/copernicus-marine-toolbox adapter configured")
else:
    _logger.debug("mercator-ocean/copernicus-marine-toolbox adapter not configured")
