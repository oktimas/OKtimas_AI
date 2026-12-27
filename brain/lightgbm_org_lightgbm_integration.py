"""LightGBM integration for OKTIMAS.

LightGBM (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightgbm-org/lightgbm

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTGBM_ORG_LIGHTGBM_URL',)
_LIGHTGBM_ORG_LIGHTGBM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTGBM_ORG_LIGHTGBM_ENDPOINT = _val
        break
_LIGHTGBM_ORG_LIGHTGBM_AVAILABLE = bool(_LIGHTGBM_ORG_LIGHTGBM_ENDPOINT)
_LIGHTGBM_ORG_LIGHTGBM_IMPORT_ERROR = None if _LIGHTGBM_ORG_LIGHTGBM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LightGBM adapter"
)


_logger = logging.getLogger("oktimas.lightgbm_org_lightgbm")


def is_lightgbm_org_lightgbm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTGBM_ORG_LIGHTGBM_AVAILABLE


def lightgbm_org_lightgbm_memory_add(text: str, namespace: str = "lightgbm_org_lightgbm") -> str:
    """Store a note in the OKTIMAS memory layer under the LightGBM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightgbm_org_lightgbm_memory_search(query: str, namespace: str = "lightgbm_org_lightgbm", k: int = 3) -> list:
    """Search OKTIMAS memory for LightGBM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightgbm_org_lightgbm_get_info() -> dict:
    """Return LightGBM integration info for discovery/registry."""
    return {
        "name": "LightGBM",
        "repo": "https://github.com/lightgbm-org/lightgbm",
        "license": "MIT",
        "kind": "adapter",
        "available": _LIGHTGBM_ORG_LIGHTGBM_AVAILABLE,
        "load_error": _LIGHTGBM_ORG_LIGHTGBM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightgbm_org_lightgbm_available",
            "lightgbm_org_lightgbm_memory_add",
            "lightgbm_org_lightgbm_memory_search",
        ],
    }


__all__ = [
    "is_lightgbm_org_lightgbm_available",
    "lightgbm_org_lightgbm_memory_add",
    "lightgbm_org_lightgbm_memory_search",
    "lightgbm_org_lightgbm_get_info",
]

if _LIGHTGBM_ORG_LIGHTGBM_AVAILABLE:
    _logger.info("LightGBM adapter configured")
else:
    _logger.debug("LightGBM adapter not configured")
