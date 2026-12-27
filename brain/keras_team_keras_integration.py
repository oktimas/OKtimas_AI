"""keras integration for OKTIMAS.

keras (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/keras-team/keras

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KERAS_TEAM_KERAS_URL',)
_KERAS_TEAM_KERAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KERAS_TEAM_KERAS_ENDPOINT = _val
        break
_KERAS_TEAM_KERAS_AVAILABLE = bool(_KERAS_TEAM_KERAS_ENDPOINT)
_KERAS_TEAM_KERAS_IMPORT_ERROR = None if _KERAS_TEAM_KERAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the keras adapter"
)


_logger = logging.getLogger("oktimas.keras_team_keras")


def is_keras_team_keras_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KERAS_TEAM_KERAS_AVAILABLE


def keras_team_keras_memory_add(text: str, namespace: str = "keras_team_keras") -> str:
    """Store a note in the OKTIMAS memory layer under the keras namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def keras_team_keras_memory_search(query: str, namespace: str = "keras_team_keras", k: int = 3) -> list:
    """Search OKTIMAS memory for keras notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def keras_team_keras_get_info() -> dict:
    """Return keras integration info for discovery/registry."""
    return {
        "name": "keras",
        "repo": "https://github.com/keras-team/keras",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KERAS_TEAM_KERAS_AVAILABLE,
        "load_error": _KERAS_TEAM_KERAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_keras_team_keras_available",
            "keras_team_keras_memory_add",
            "keras_team_keras_memory_search",
        ],
    }


__all__ = [
    "is_keras_team_keras_available",
    "keras_team_keras_memory_add",
    "keras_team_keras_memory_search",
    "keras_team_keras_get_info",
]

if _KERAS_TEAM_KERAS_AVAILABLE:
    _logger.info("keras adapter configured")
else:
    _logger.debug("keras adapter not configured")
