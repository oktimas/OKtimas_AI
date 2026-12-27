"""texastribune/data-visuals integration for OKTIMAS.

texastribune/data-visuals (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/texastribune/data-visuals

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEXASTRIBUNE_DATA_VISUALS_URL',)
_TEXASTRIBUNE_DATA_VISUALS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEXASTRIBUNE_DATA_VISUALS_ENDPOINT = _val
        break
_TEXASTRIBUNE_DATA_VISUALS_AVAILABLE = bool(_TEXASTRIBUNE_DATA_VISUALS_ENDPOINT)
_TEXASTRIBUNE_DATA_VISUALS_IMPORT_ERROR = None if _TEXASTRIBUNE_DATA_VISUALS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the texastribune/data-visuals adapter"
)


_logger = logging.getLogger("oktimas.texastribune_data_visuals")


def is_texastribune_data_visuals_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEXASTRIBUNE_DATA_VISUALS_AVAILABLE


def texastribune_data_visuals_memory_add(text: str, namespace: str = "texastribune_data_visuals") -> str:
    """Store a note in the OKTIMAS memory layer under the texastribune/data-visuals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def texastribune_data_visuals_memory_search(query: str, namespace: str = "texastribune_data_visuals", k: int = 3) -> list:
    """Search OKTIMAS memory for texastribune/data-visuals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def texastribune_data_visuals_get_info() -> dict:
    """Return texastribune/data-visuals integration info for discovery/registry."""
    return {
        "name": "texastribune/data-visuals",
        "repo": "https://github.com/texastribune/data-visuals",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEXASTRIBUNE_DATA_VISUALS_AVAILABLE,
        "load_error": _TEXASTRIBUNE_DATA_VISUALS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_texastribune_data_visuals_available",
            "texastribune_data_visuals_memory_add",
            "texastribune_data_visuals_memory_search",
        ],
    }


__all__ = [
    "is_texastribune_data_visuals_available",
    "texastribune_data_visuals_memory_add",
    "texastribune_data_visuals_memory_search",
    "texastribune_data_visuals_get_info",
]

if _TEXASTRIBUNE_DATA_VISUALS_AVAILABLE:
    _logger.info("texastribune/data-visuals adapter configured")
else:
    _logger.debug("texastribune/data-visuals adapter not configured")
