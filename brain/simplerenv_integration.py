"""SimplerEnv integration for OKTIMAS.

SimplerEnv (unverified) [531] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simpler-env/SimplerEnv

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMPLERENV_URL',)
_SIMPLERENV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMPLERENV_ENDPOINT = _val
        break
_SIMPLERENV_AVAILABLE = bool(_SIMPLERENV_ENDPOINT)
_SIMPLERENV_IMPORT_ERROR = None if _SIMPLERENV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SimplerEnv adapter"
)


_logger = logging.getLogger("oktimas.simplerenv")


def is_simplerenv_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMPLERENV_AVAILABLE


def simplerenv_memory_add(text: str, namespace: str = "simplerenv") -> str:
    """Store a note in the OKTIMAS memory layer under the SimplerEnv namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simplerenv_memory_search(query: str, namespace: str = "simplerenv", k: int = 3) -> list:
    """Search OKTIMAS memory for SimplerEnv notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simplerenv_get_info() -> dict:
    """Return SimplerEnv integration info for discovery/registry."""
    return {
        "name": "SimplerEnv",
        "repo": "https://github.com/simpler-env/SimplerEnv",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMPLERENV_AVAILABLE,
        "load_error": _SIMPLERENV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simplerenv_available",
            "simplerenv_memory_add",
            "simplerenv_memory_search",
        ],
    }


__all__ = [
    "is_simplerenv_available",
    "simplerenv_memory_add",
    "simplerenv_memory_search",
    "simplerenv_get_info",
]

if _SIMPLERENV_AVAILABLE:
    _logger.info("SimplerEnv adapter configured")
else:
    _logger.debug("SimplerEnv adapter not configured")
