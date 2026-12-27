"""MLRun integration for OKTIMAS.

MLRun (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlrun/mlrun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLRUN_URL',)
_MLRUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLRUN_ENDPOINT = _val
        break
_MLRUN_AVAILABLE = bool(_MLRUN_ENDPOINT)
_MLRUN_IMPORT_ERROR = None if _MLRUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MLRun adapter"
)


_logger = logging.getLogger("oktimas.mlrun")


def is_mlrun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLRUN_AVAILABLE


def mlrun_memory_add(text: str, namespace: str = "mlrun") -> str:
    """Store a note in the OKTIMAS memory layer under the MLRun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlrun_memory_search(query: str, namespace: str = "mlrun", k: int = 3) -> list:
    """Search OKTIMAS memory for MLRun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlrun_get_info() -> dict:
    """Return MLRun integration info for discovery/registry."""
    return {
        "name": "MLRun",
        "repo": "https://github.com/mlrun/mlrun",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLRUN_AVAILABLE,
        "load_error": _MLRUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlrun_available",
            "mlrun_memory_add",
            "mlrun_memory_search",
        ],
    }


__all__ = [
    "is_mlrun_available",
    "mlrun_memory_add",
    "mlrun_memory_search",
    "mlrun_get_info",
]

if _MLRUN_AVAILABLE:
    _logger.info("MLRun adapter configured")
else:
    _logger.debug("MLRun adapter not configured")
