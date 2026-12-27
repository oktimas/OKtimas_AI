"""mlcommons/modelbench integration for OKTIMAS.

mlcommons/modelbench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlcommons/modelbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLCOMMONS_MODELBENCH_URL',)
_MLCOMMONS_MODELBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLCOMMONS_MODELBENCH_ENDPOINT = _val
        break
_MLCOMMONS_MODELBENCH_AVAILABLE = bool(_MLCOMMONS_MODELBENCH_ENDPOINT)
_MLCOMMONS_MODELBENCH_IMPORT_ERROR = None if _MLCOMMONS_MODELBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlcommons/modelbench adapter"
)


_logger = logging.getLogger("oktimas.mlcommons_modelbench")


def is_mlcommons_modelbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLCOMMONS_MODELBENCH_AVAILABLE


def mlcommons_modelbench_memory_add(text: str, namespace: str = "mlcommons_modelbench") -> str:
    """Store a note in the OKTIMAS memory layer under the mlcommons/modelbench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlcommons_modelbench_memory_search(query: str, namespace: str = "mlcommons_modelbench", k: int = 3) -> list:
    """Search OKTIMAS memory for mlcommons/modelbench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlcommons_modelbench_get_info() -> dict:
    """Return mlcommons/modelbench integration info for discovery/registry."""
    return {
        "name": "mlcommons/modelbench",
        "repo": "https://github.com/mlcommons/modelbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLCOMMONS_MODELBENCH_AVAILABLE,
        "load_error": _MLCOMMONS_MODELBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlcommons_modelbench_available",
            "mlcommons_modelbench_memory_add",
            "mlcommons_modelbench_memory_search",
        ],
    }


__all__ = [
    "is_mlcommons_modelbench_available",
    "mlcommons_modelbench_memory_add",
    "mlcommons_modelbench_memory_search",
    "mlcommons_modelbench_get_info",
]

if _MLCOMMONS_MODELBENCH_AVAILABLE:
    _logger.info("mlcommons/modelbench adapter configured")
else:
    _logger.debug("mlcommons/modelbench adapter not configured")
