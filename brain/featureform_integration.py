"""Featureform integration for OKTIMAS.

Featureform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/featureform/featureform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FEATUREFORM_URL',)
_FEATUREFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FEATUREFORM_ENDPOINT = _val
        break
_FEATUREFORM_AVAILABLE = bool(_FEATUREFORM_ENDPOINT)
_FEATUREFORM_IMPORT_ERROR = None if _FEATUREFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Featureform adapter"
)


_logger = logging.getLogger("oktimas.featureform")


def is_featureform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FEATUREFORM_AVAILABLE


def featureform_memory_add(text: str, namespace: str = "featureform") -> str:
    """Store a note in the OKTIMAS memory layer under the Featureform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def featureform_memory_search(query: str, namespace: str = "featureform", k: int = 3) -> list:
    """Search OKTIMAS memory for Featureform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def featureform_get_info() -> dict:
    """Return Featureform integration info for discovery/registry."""
    return {
        "name": "Featureform",
        "repo": "https://github.com/featureform/featureform",
        "license": "unverified",
        "kind": "adapter",
        "available": _FEATUREFORM_AVAILABLE,
        "load_error": _FEATUREFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_featureform_available",
            "featureform_memory_add",
            "featureform_memory_search",
        ],
    }


__all__ = [
    "is_featureform_available",
    "featureform_memory_add",
    "featureform_memory_search",
    "featureform_get_info",
]

if _FEATUREFORM_AVAILABLE:
    _logger.info("Featureform adapter configured")
else:
    _logger.debug("Featureform adapter not configured")
