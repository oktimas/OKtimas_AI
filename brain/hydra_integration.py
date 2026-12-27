"""ory-hydra integration for OKTIMAS.

ory-hydra (unverified) [1458] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ory/hydra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HYDRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYDRA_ENDPOINT = _val
        break
_HYDRA_AVAILABLE = bool(_HYDRA_ENDPOINT)
_HYDRA_IMPORT_ERROR = None if _HYDRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ory-hydra adapter"
)


_logger = logging.getLogger("oktimas.hydra")


def is_hydra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYDRA_AVAILABLE


def hydra_memory_add(text: str, namespace: str = "hydra") -> str:
    """Store a note in the OKTIMAS memory layer under the ory-hydra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hydra_memory_search(query: str, namespace: str = "hydra", k: int = 3) -> list:
    """Search OKTIMAS memory for ory-hydra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hydra_get_info() -> dict:
    """Return ory-hydra integration info for discovery/registry."""
    return {
        "name": "ory-hydra",
        "repo": "https://github.com/ory/hydra",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYDRA_AVAILABLE,
        "load_error": _HYDRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hydra_available",
            "hydra_memory_add",
            "hydra_memory_search",
        ],
    }


__all__ = [
    "is_hydra_available",
    "hydra_memory_add",
    "hydra_memory_search",
    "hydra_get_info",
]

if _HYDRA_AVAILABLE:
    _logger.info("ory-hydra adapter configured")
else:
    _logger.debug("ory-hydra adapter not configured")
