"""jarvis-registry integration for OKTIMAS.

jarvis-registry (Apache-2.0) [18] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ascending-llc/jarvis-registry

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JARVIS_REGISTRY_I_URL',)
_JARVIS_REGISTRY_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JARVIS_REGISTRY_I_ENDPOINT = _val
        break
_JARVIS_REGISTRY_I_AVAILABLE = bool(_JARVIS_REGISTRY_I_ENDPOINT)
_JARVIS_REGISTRY_I_IMPORT_ERROR = None if _JARVIS_REGISTRY_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jarvis-registry adapter"
)


_logger = logging.getLogger("oktimas.jarvis_registry_i")


def is_jarvis_registry_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JARVIS_REGISTRY_I_AVAILABLE


def jarvis_registry_i_memory_add(text: str, namespace: str = "jarvis_registry_i") -> str:
    """Store a note in the OKTIMAS memory layer under the jarvis-registry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jarvis_registry_i_memory_search(query: str, namespace: str = "jarvis_registry_i", k: int = 3) -> list:
    """Search OKTIMAS memory for jarvis-registry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jarvis_registry_i_get_info() -> dict:
    """Return jarvis-registry integration info for discovery/registry."""
    return {
        "name": "jarvis-registry",
        "repo": "https://github.com/ascending-llc/jarvis-registry",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JARVIS_REGISTRY_I_AVAILABLE,
        "load_error": _JARVIS_REGISTRY_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jarvis_registry_i_available",
            "jarvis_registry_i_memory_add",
            "jarvis_registry_i_memory_search",
        ],
    }


__all__ = [
    "is_jarvis_registry_i_available",
    "jarvis_registry_i_memory_add",
    "jarvis_registry_i_memory_search",
    "jarvis_registry_i_get_info",
]

if _JARVIS_REGISTRY_I_AVAILABLE:
    _logger.info("jarvis-registry adapter configured")
else:
    _logger.debug("jarvis-registry adapter not configured")
