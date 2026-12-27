"""EAGLE VLM integration for OKTIMAS.

EAGLE VLM (unverified) [94] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVlabs/EAGLE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EAGLE_VLM_URL',)
_EAGLE_VLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EAGLE_VLM_ENDPOINT = _val
        break
_EAGLE_VLM_AVAILABLE = bool(_EAGLE_VLM_ENDPOINT)
_EAGLE_VLM_IMPORT_ERROR = None if _EAGLE_VLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EAGLE VLM adapter"
)


_logger = logging.getLogger("oktimas.eagle_vlm")


def is_eagle_vlm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EAGLE_VLM_AVAILABLE


def eagle_vlm_memory_add(text: str, namespace: str = "eagle_vlm") -> str:
    """Store a note in the OKTIMAS memory layer under the EAGLE VLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eagle_vlm_memory_search(query: str, namespace: str = "eagle_vlm", k: int = 3) -> list:
    """Search OKTIMAS memory for EAGLE VLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eagle_vlm_get_info() -> dict:
    """Return EAGLE VLM integration info for discovery/registry."""
    return {
        "name": "EAGLE VLM",
        "repo": "https://github.com/NVlabs/EAGLE",
        "license": "unverified",
        "kind": "adapter",
        "available": _EAGLE_VLM_AVAILABLE,
        "load_error": _EAGLE_VLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eagle_vlm_available",
            "eagle_vlm_memory_add",
            "eagle_vlm_memory_search",
        ],
    }


__all__ = [
    "is_eagle_vlm_available",
    "eagle_vlm_memory_add",
    "eagle_vlm_memory_search",
    "eagle_vlm_get_info",
]

if _EAGLE_VLM_AVAILABLE:
    _logger.info("EAGLE VLM adapter configured")
else:
    _logger.debug("EAGLE VLM adapter not configured")
