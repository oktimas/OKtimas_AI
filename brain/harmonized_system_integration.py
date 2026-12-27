"""harmonized-system integration for OKTIMAS.

harmonized-system (unverified) [1620] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datasets/harmonized-system

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HARMONIZED_SYSTEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARMONIZED_SYSTEM_ENDPOINT = _val
        break
_HARMONIZED_SYSTEM_AVAILABLE = bool(_HARMONIZED_SYSTEM_ENDPOINT)
_HARMONIZED_SYSTEM_IMPORT_ERROR = None if _HARMONIZED_SYSTEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the harmonized-system adapter"
)


_logger = logging.getLogger("oktimas.harmonized_system")


def is_harmonized_system_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARMONIZED_SYSTEM_AVAILABLE


def harmonized_system_memory_add(text: str, namespace: str = "harmonized_system") -> str:
    """Store a note in the OKTIMAS memory layer under the harmonized-system namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harmonized_system_memory_search(query: str, namespace: str = "harmonized_system", k: int = 3) -> list:
    """Search OKTIMAS memory for harmonized-system notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harmonized_system_get_info() -> dict:
    """Return harmonized-system integration info for discovery/registry."""
    return {
        "name": "harmonized-system",
        "repo": "https://github.com/datasets/harmonized-system",
        "license": "unverified",
        "kind": "adapter",
        "available": _HARMONIZED_SYSTEM_AVAILABLE,
        "load_error": _HARMONIZED_SYSTEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harmonized_system_available",
            "harmonized_system_memory_add",
            "harmonized_system_memory_search",
        ],
    }


__all__ = [
    "is_harmonized_system_available",
    "harmonized_system_memory_add",
    "harmonized_system_memory_search",
    "harmonized_system_get_info",
]

if _HARMONIZED_SYSTEM_AVAILABLE:
    _logger.info("harmonized-system adapter configured")
else:
    _logger.debug("harmonized-system adapter not configured")
