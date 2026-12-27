"""EfficientSAM integration for OKTIMAS.

EfficientSAM (unverified) [143] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yformer/EfficientSAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EFFICIENTSAM_URL',)
_EFFICIENTSAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EFFICIENTSAM_ENDPOINT = _val
        break
_EFFICIENTSAM_AVAILABLE = bool(_EFFICIENTSAM_ENDPOINT)
_EFFICIENTSAM_IMPORT_ERROR = None if _EFFICIENTSAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EfficientSAM adapter"
)


_logger = logging.getLogger("oktimas.efficientsam")


def is_efficientsam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EFFICIENTSAM_AVAILABLE


def efficientsam_memory_add(text: str, namespace: str = "efficientsam") -> str:
    """Store a note in the OKTIMAS memory layer under the EfficientSAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def efficientsam_memory_search(query: str, namespace: str = "efficientsam", k: int = 3) -> list:
    """Search OKTIMAS memory for EfficientSAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def efficientsam_get_info() -> dict:
    """Return EfficientSAM integration info for discovery/registry."""
    return {
        "name": "EfficientSAM",
        "repo": "https://github.com/yformer/EfficientSAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _EFFICIENTSAM_AVAILABLE,
        "load_error": _EFFICIENTSAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_efficientsam_available",
            "efficientsam_memory_add",
            "efficientsam_memory_search",
        ],
    }


__all__ = [
    "is_efficientsam_available",
    "efficientsam_memory_add",
    "efficientsam_memory_search",
    "efficientsam_get_info",
]

if _EFFICIENTSAM_AVAILABLE:
    _logger.info("EfficientSAM adapter configured")
else:
    _logger.debug("EfficientSAM adapter not configured")
