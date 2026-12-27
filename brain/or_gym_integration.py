"""OR-Gym integration for OKTIMAS.

OR-Gym (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hubbs5/or-gym

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OR_GYM_URL',)
_OR_GYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OR_GYM_ENDPOINT = _val
        break
_OR_GYM_AVAILABLE = bool(_OR_GYM_ENDPOINT)
_OR_GYM_IMPORT_ERROR = None if _OR_GYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OR-Gym adapter"
)


_logger = logging.getLogger("oktimas.or_gym")


def is_or_gym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OR_GYM_AVAILABLE


def or_gym_memory_add(text: str, namespace: str = "or_gym") -> str:
    """Store a note in the OKTIMAS memory layer under the OR-Gym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def or_gym_memory_search(query: str, namespace: str = "or_gym", k: int = 3) -> list:
    """Search OKTIMAS memory for OR-Gym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def or_gym_get_info() -> dict:
    """Return OR-Gym integration info for discovery/registry."""
    return {
        "name": "OR-Gym",
        "repo": "https://github.com/hubbs5/or-gym",
        "license": "unverified",
        "kind": "adapter",
        "available": _OR_GYM_AVAILABLE,
        "load_error": _OR_GYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_or_gym_available",
            "or_gym_memory_add",
            "or_gym_memory_search",
        ],
    }


__all__ = [
    "is_or_gym_available",
    "or_gym_memory_add",
    "or_gym_memory_search",
    "or_gym_get_info",
]

if _OR_GYM_AVAILABLE:
    _logger.info("OR-Gym adapter configured")
else:
    _logger.debug("OR-Gym adapter not configured")
