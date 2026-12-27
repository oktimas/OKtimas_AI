"""AutoDock Vina integration for OKTIMAS.

AutoDock Vina (unverified) [979] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/forlilab/AutoDock-Vina

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AUTODOCK_VINA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTODOCK_VINA_ENDPOINT = _val
        break
_AUTODOCK_VINA_AVAILABLE = bool(_AUTODOCK_VINA_ENDPOINT)
_AUTODOCK_VINA_IMPORT_ERROR = None if _AUTODOCK_VINA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoDock Vina adapter"
)


_logger = logging.getLogger("oktimas.autodock_vina")


def is_autodock_vina_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTODOCK_VINA_AVAILABLE


def autodock_vina_memory_add(text: str, namespace: str = "autodock_vina") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoDock Vina namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autodock_vina_memory_search(query: str, namespace: str = "autodock_vina", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoDock Vina notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autodock_vina_get_info() -> dict:
    """Return AutoDock Vina integration info for discovery/registry."""
    return {
        "name": "AutoDock Vina",
        "repo": "https://github.com/forlilab/AutoDock-Vina",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTODOCK_VINA_AVAILABLE,
        "load_error": _AUTODOCK_VINA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autodock_vina_available",
            "autodock_vina_memory_add",
            "autodock_vina_memory_search",
        ],
    }


__all__ = [
    "is_autodock_vina_available",
    "autodock_vina_memory_add",
    "autodock_vina_memory_search",
    "autodock_vina_get_info",
]

if _AUTODOCK_VINA_AVAILABLE:
    _logger.info("AutoDock Vina adapter configured")
else:
    _logger.debug("AutoDock Vina adapter not configured")
