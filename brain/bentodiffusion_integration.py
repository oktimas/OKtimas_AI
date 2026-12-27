"""BentoDiffusion integration for OKTIMAS.

BentoDiffusion (Apache-2.0) [156] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bentoml/BentoDiffusion

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BENTODIFFUSION_URL',)
_BENTODIFFUSION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BENTODIFFUSION_ENDPOINT = _val
        break
_BENTODIFFUSION_AVAILABLE = bool(_BENTODIFFUSION_ENDPOINT)
_BENTODIFFUSION_IMPORT_ERROR = None if _BENTODIFFUSION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BentoDiffusion adapter"
)


_logger = logging.getLogger("oktimas.bentodiffusion")


def is_bentodiffusion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BENTODIFFUSION_AVAILABLE


def bentodiffusion_memory_add(text: str, namespace: str = "bentodiffusion") -> str:
    """Store a note in the OKTIMAS memory layer under the BentoDiffusion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bentodiffusion_memory_search(query: str, namespace: str = "bentodiffusion", k: int = 3) -> list:
    """Search OKTIMAS memory for BentoDiffusion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bentodiffusion_get_info() -> dict:
    """Return BentoDiffusion integration info for discovery/registry."""
    return {
        "name": "BentoDiffusion",
        "repo": "https://github.com/bentoml/BentoDiffusion",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BENTODIFFUSION_AVAILABLE,
        "load_error": _BENTODIFFUSION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bentodiffusion_available",
            "bentodiffusion_memory_add",
            "bentodiffusion_memory_search",
        ],
    }


__all__ = [
    "is_bentodiffusion_available",
    "bentodiffusion_memory_add",
    "bentodiffusion_memory_search",
    "bentodiffusion_get_info",
]

if _BENTODIFFUSION_AVAILABLE:
    _logger.info("BentoDiffusion adapter configured")
else:
    _logger.debug("BentoDiffusion adapter not configured")
