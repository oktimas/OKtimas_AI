"""GenericAgent integration for OKTIMAS.

GenericAgent (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lsdefine/genericagent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LSDEFINE_GENERICAGENT_URL',)
_LSDEFINE_GENERICAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LSDEFINE_GENERICAGENT_ENDPOINT = _val
        break
_LSDEFINE_GENERICAGENT_AVAILABLE = bool(_LSDEFINE_GENERICAGENT_ENDPOINT)
_LSDEFINE_GENERICAGENT_IMPORT_ERROR = None if _LSDEFINE_GENERICAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GenericAgent adapter"
)


_logger = logging.getLogger("oktimas.lsdefine_genericagent")


def is_lsdefine_genericagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LSDEFINE_GENERICAGENT_AVAILABLE


def lsdefine_genericagent_memory_add(text: str, namespace: str = "lsdefine_genericagent") -> str:
    """Store a note in the OKTIMAS memory layer under the GenericAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lsdefine_genericagent_memory_search(query: str, namespace: str = "lsdefine_genericagent", k: int = 3) -> list:
    """Search OKTIMAS memory for GenericAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lsdefine_genericagent_get_info() -> dict:
    """Return GenericAgent integration info for discovery/registry."""
    return {
        "name": "GenericAgent",
        "repo": "https://github.com/lsdefine/genericagent",
        "license": "MIT",
        "kind": "adapter",
        "available": _LSDEFINE_GENERICAGENT_AVAILABLE,
        "load_error": _LSDEFINE_GENERICAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lsdefine_genericagent_available",
            "lsdefine_genericagent_memory_add",
            "lsdefine_genericagent_memory_search",
        ],
    }


__all__ = [
    "is_lsdefine_genericagent_available",
    "lsdefine_genericagent_memory_add",
    "lsdefine_genericagent_memory_search",
    "lsdefine_genericagent_get_info",
]

if _LSDEFINE_GENERICAGENT_AVAILABLE:
    _logger.info("GenericAgent adapter configured")
else:
    _logger.debug("GenericAgent adapter not configured")
