"""stable-baselines3 integration for OKTIMAS.

stable-baselines3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DLR-RM/stable-baselines3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STABLE_BASELINES3_URL',)
_STABLE_BASELINES3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STABLE_BASELINES3_ENDPOINT = _val
        break
_STABLE_BASELINES3_AVAILABLE = bool(_STABLE_BASELINES3_ENDPOINT)
_STABLE_BASELINES3_IMPORT_ERROR = None if _STABLE_BASELINES3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stable-baselines3 adapter"
)


_logger = logging.getLogger("oktimas.stable_baselines3")


def is_stable_baselines3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STABLE_BASELINES3_AVAILABLE


def stable_baselines3_memory_add(text: str, namespace: str = "stable_baselines3") -> str:
    """Store a note in the OKTIMAS memory layer under the stable-baselines3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stable_baselines3_memory_search(query: str, namespace: str = "stable_baselines3", k: int = 3) -> list:
    """Search OKTIMAS memory for stable-baselines3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stable_baselines3_get_info() -> dict:
    """Return stable-baselines3 integration info for discovery/registry."""
    return {
        "name": "stable-baselines3",
        "repo": "https://github.com/DLR-RM/stable-baselines3",
        "license": "unverified",
        "kind": "adapter",
        "available": _STABLE_BASELINES3_AVAILABLE,
        "load_error": _STABLE_BASELINES3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stable_baselines3_available",
            "stable_baselines3_memory_add",
            "stable_baselines3_memory_search",
        ],
    }


__all__ = [
    "is_stable_baselines3_available",
    "stable_baselines3_memory_add",
    "stable_baselines3_memory_search",
    "stable_baselines3_get_info",
]

if _STABLE_BASELINES3_AVAILABLE:
    _logger.info("stable-baselines3 adapter configured")
else:
    _logger.debug("stable-baselines3 adapter not configured")
