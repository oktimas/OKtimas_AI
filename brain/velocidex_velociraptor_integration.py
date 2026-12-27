"""Velocidex/velociraptor integration for OKTIMAS.

Velocidex/velociraptor (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/velocidex/velociraptor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VELOCIDEX_VELOCIRAPTOR_URL',)
_VELOCIDEX_VELOCIRAPTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VELOCIDEX_VELOCIRAPTOR_ENDPOINT = _val
        break
_VELOCIDEX_VELOCIRAPTOR_AVAILABLE = bool(_VELOCIDEX_VELOCIRAPTOR_ENDPOINT)
_VELOCIDEX_VELOCIRAPTOR_IMPORT_ERROR = None if _VELOCIDEX_VELOCIRAPTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Velocidex/velociraptor adapter"
)


_logger = logging.getLogger("oktimas.velocidex_velociraptor")


def is_velocidex_velociraptor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VELOCIDEX_VELOCIRAPTOR_AVAILABLE


def velocidex_velociraptor_memory_add(text: str, namespace: str = "velocidex_velociraptor") -> str:
    """Store a note in the OKTIMAS memory layer under the Velocidex/velociraptor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def velocidex_velociraptor_memory_search(query: str, namespace: str = "velocidex_velociraptor", k: int = 3) -> list:
    """Search OKTIMAS memory for Velocidex/velociraptor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def velocidex_velociraptor_get_info() -> dict:
    """Return Velocidex/velociraptor integration info for discovery/registry."""
    return {
        "name": "Velocidex/velociraptor",
        "repo": "https://github.com/velocidex/velociraptor",
        "license": "unverified",
        "kind": "adapter",
        "available": _VELOCIDEX_VELOCIRAPTOR_AVAILABLE,
        "load_error": _VELOCIDEX_VELOCIRAPTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_velocidex_velociraptor_available",
            "velocidex_velociraptor_memory_add",
            "velocidex_velociraptor_memory_search",
        ],
    }


__all__ = [
    "is_velocidex_velociraptor_available",
    "velocidex_velociraptor_memory_add",
    "velocidex_velociraptor_memory_search",
    "velocidex_velociraptor_get_info",
]

if _VELOCIDEX_VELOCIRAPTOR_AVAILABLE:
    _logger.info("Velocidex/velociraptor adapter configured")
else:
    _logger.debug("Velocidex/velociraptor adapter not configured")
