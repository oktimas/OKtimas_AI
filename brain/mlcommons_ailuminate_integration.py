"""mlcommons/ailuminate integration for OKTIMAS.

mlcommons/ailuminate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlcommons/ailuminate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLCOMMONS_AILUMINATE_URL',)
_MLCOMMONS_AILUMINATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLCOMMONS_AILUMINATE_ENDPOINT = _val
        break
_MLCOMMONS_AILUMINATE_AVAILABLE = bool(_MLCOMMONS_AILUMINATE_ENDPOINT)
_MLCOMMONS_AILUMINATE_IMPORT_ERROR = None if _MLCOMMONS_AILUMINATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlcommons/ailuminate adapter"
)


_logger = logging.getLogger("oktimas.mlcommons_ailuminate")


def is_mlcommons_ailuminate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLCOMMONS_AILUMINATE_AVAILABLE


def mlcommons_ailuminate_memory_add(text: str, namespace: str = "mlcommons_ailuminate") -> str:
    """Store a note in the OKTIMAS memory layer under the mlcommons/ailuminate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlcommons_ailuminate_memory_search(query: str, namespace: str = "mlcommons_ailuminate", k: int = 3) -> list:
    """Search OKTIMAS memory for mlcommons/ailuminate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlcommons_ailuminate_get_info() -> dict:
    """Return mlcommons/ailuminate integration info for discovery/registry."""
    return {
        "name": "mlcommons/ailuminate",
        "repo": "https://github.com/mlcommons/ailuminate",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLCOMMONS_AILUMINATE_AVAILABLE,
        "load_error": _MLCOMMONS_AILUMINATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlcommons_ailuminate_available",
            "mlcommons_ailuminate_memory_add",
            "mlcommons_ailuminate_memory_search",
        ],
    }


__all__ = [
    "is_mlcommons_ailuminate_available",
    "mlcommons_ailuminate_memory_add",
    "mlcommons_ailuminate_memory_search",
    "mlcommons_ailuminate_get_info",
]

if _MLCOMMONS_AILUMINATE_AVAILABLE:
    _logger.info("mlcommons/ailuminate adapter configured")
else:
    _logger.debug("mlcommons/ailuminate adapter not configured")
