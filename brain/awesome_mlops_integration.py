"""awesome-mlops integration for OKTIMAS.

awesome-mlops (unverified) [1380] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/visenger/awesome-mlops

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AWESOME_MLOPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_MLOPS_ENDPOINT = _val
        break
_AWESOME_MLOPS_AVAILABLE = bool(_AWESOME_MLOPS_ENDPOINT)
_AWESOME_MLOPS_IMPORT_ERROR = None if _AWESOME_MLOPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-mlops adapter"
)


_logger = logging.getLogger("oktimas.awesome_mlops")


def is_awesome_mlops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_MLOPS_AVAILABLE


def awesome_mlops_memory_add(text: str, namespace: str = "awesome_mlops") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-mlops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_mlops_memory_search(query: str, namespace: str = "awesome_mlops", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-mlops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_mlops_get_info() -> dict:
    """Return awesome-mlops integration info for discovery/registry."""
    return {
        "name": "awesome-mlops",
        "repo": "https://github.com/visenger/awesome-mlops",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_MLOPS_AVAILABLE,
        "load_error": _AWESOME_MLOPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_mlops_available",
            "awesome_mlops_memory_add",
            "awesome_mlops_memory_search",
        ],
    }


__all__ = [
    "is_awesome_mlops_available",
    "awesome_mlops_memory_add",
    "awesome_mlops_memory_search",
    "awesome_mlops_get_info",
]

if _AWESOME_MLOPS_AVAILABLE:
    _logger.info("awesome-mlops adapter configured")
else:
    _logger.debug("awesome-mlops adapter not configured")
