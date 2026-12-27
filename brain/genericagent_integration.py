"""GenericAgent integration for OKTIMAS.

GenericAgent (MIT) [26] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lsdefine/GenericAgent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENERICAGENT_URL',)
_GENERICAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENERICAGENT_ENDPOINT = _val
        break
_GENERICAGENT_AVAILABLE = bool(_GENERICAGENT_ENDPOINT)
_GENERICAGENT_IMPORT_ERROR = None if _GENERICAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GenericAgent adapter"
)


_logger = logging.getLogger("oktimas.genericagent")


def is_genericagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENERICAGENT_AVAILABLE


def genericagent_memory_add(text: str, namespace: str = "genericagent") -> str:
    """Store a note in the OKTIMAS memory layer under the GenericAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genericagent_memory_search(query: str, namespace: str = "genericagent", k: int = 3) -> list:
    """Search OKTIMAS memory for GenericAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genericagent_get_info() -> dict:
    """Return GenericAgent integration info for discovery/registry."""
    return {
        "name": "GenericAgent",
        "repo": "https://github.com/lsdefine/GenericAgent",
        "license": "MIT",
        "kind": "adapter",
        "available": _GENERICAGENT_AVAILABLE,
        "load_error": _GENERICAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genericagent_available",
            "genericagent_memory_add",
            "genericagent_memory_search",
        ],
    }


__all__ = [
    "is_genericagent_available",
    "genericagent_memory_add",
    "genericagent_memory_search",
    "genericagent_get_info",
]

if _GENERICAGENT_AVAILABLE:
    _logger.info("GenericAgent adapter configured")
else:
    _logger.debug("GenericAgent adapter not configured")
