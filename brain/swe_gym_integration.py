"""SWE-Gym integration for OKTIMAS.

SWE-Gym (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/swe-gym/swe-gym

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SWE_GYM_URL',)
_SWE_GYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWE_GYM_ENDPOINT = _val
        break
_SWE_GYM_AVAILABLE = bool(_SWE_GYM_ENDPOINT)
_SWE_GYM_IMPORT_ERROR = None if _SWE_GYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SWE-Gym adapter"
)


_logger = logging.getLogger("oktimas.swe_gym")


def is_swe_gym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWE_GYM_AVAILABLE


def swe_gym_memory_add(text: str, namespace: str = "swe_gym") -> str:
    """Store a note in the OKTIMAS memory layer under the SWE-Gym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swe_gym_memory_search(query: str, namespace: str = "swe_gym", k: int = 3) -> list:
    """Search OKTIMAS memory for SWE-Gym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swe_gym_get_info() -> dict:
    """Return SWE-Gym integration info for discovery/registry."""
    return {
        "name": "SWE-Gym",
        "repo": "https://github.com/swe-gym/swe-gym",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWE_GYM_AVAILABLE,
        "load_error": _SWE_GYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_swe_gym_available",
            "swe_gym_memory_add",
            "swe_gym_memory_search",
        ],
    }


__all__ = [
    "is_swe_gym_available",
    "swe_gym_memory_add",
    "swe_gym_memory_search",
    "swe_gym_get_info",
]

if _SWE_GYM_AVAILABLE:
    _logger.info("SWE-Gym adapter configured")
else:
    _logger.debug("SWE-Gym adapter not configured")
