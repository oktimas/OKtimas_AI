"""RFdiffusion integration for OKTIMAS.

Protein diffusion design pipeline (GPU).
https://github.com/RosettaCommons/RFdiffusion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RFDIFFUSION_DIR',)
_RFDIFFUSION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RFDIFFUSION_ENDPOINT = _val
        break
_RFDIFFUSION_AVAILABLE = bool(_RFDIFFUSION_ENDPOINT)
_RFDIFFUSION_IMPORT_ERROR = None if _RFDIFFUSION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RFdiffusion adapter"
)


_logger = logging.getLogger("oktimas.rfdiffusion")


def is_rfdiffusion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RFDIFFUSION_AVAILABLE


def rfdiffusion_memory_add(text: str, namespace: str = "rfdiffusion") -> str:
    """Store a note in the OKTIMAS memory layer under the RFdiffusion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rfdiffusion_memory_search(query: str, namespace: str = "rfdiffusion", k: int = 3) -> list:
    """Search OKTIMAS memory for RFdiffusion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rfdiffusion_get_info() -> dict:
    """Return RFdiffusion integration info for discovery/registry."""
    return {
        "name": "RFdiffusion",
        "repo": "https://github.com/RosettaCommons/RFdiffusion",
        "license": "unverified",
        "kind": "adapter",
        "available": _RFDIFFUSION_AVAILABLE,
        "load_error": _RFDIFFUSION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rfdiffusion_available",
            "rfdiffusion_memory_add",
            "rfdiffusion_memory_search",
        ],
    }


__all__ = [
    "is_rfdiffusion_available",
    "rfdiffusion_memory_add",
    "rfdiffusion_memory_search",
    "rfdiffusion_get_info",
]

if _RFDIFFUSION_AVAILABLE:
    _logger.info("RFdiffusion adapter configured")
else:
    _logger.debug("RFdiffusion adapter not configured")
