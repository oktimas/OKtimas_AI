"""codecarbon integration for OKTIMAS.

codecarbon (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlco2/codecarbon

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLCO2_CODECARBON_URL',)
_MLCO2_CODECARBON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLCO2_CODECARBON_ENDPOINT = _val
        break
_MLCO2_CODECARBON_AVAILABLE = bool(_MLCO2_CODECARBON_ENDPOINT)
_MLCO2_CODECARBON_IMPORT_ERROR = None if _MLCO2_CODECARBON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codecarbon adapter"
)


_logger = logging.getLogger("oktimas.mlco2_codecarbon")


def is_mlco2_codecarbon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLCO2_CODECARBON_AVAILABLE


def mlco2_codecarbon_memory_add(text: str, namespace: str = "mlco2_codecarbon") -> str:
    """Store a note in the OKTIMAS memory layer under the codecarbon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlco2_codecarbon_memory_search(query: str, namespace: str = "mlco2_codecarbon", k: int = 3) -> list:
    """Search OKTIMAS memory for codecarbon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlco2_codecarbon_get_info() -> dict:
    """Return codecarbon integration info for discovery/registry."""
    return {
        "name": "codecarbon",
        "repo": "https://github.com/mlco2/codecarbon",
        "license": "MIT",
        "kind": "adapter",
        "available": _MLCO2_CODECARBON_AVAILABLE,
        "load_error": _MLCO2_CODECARBON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlco2_codecarbon_available",
            "mlco2_codecarbon_memory_add",
            "mlco2_codecarbon_memory_search",
        ],
    }


__all__ = [
    "is_mlco2_codecarbon_available",
    "mlco2_codecarbon_memory_add",
    "mlco2_codecarbon_memory_search",
    "mlco2_codecarbon_get_info",
]

if _MLCO2_CODECARBON_AVAILABLE:
    _logger.info("codecarbon adapter configured")
else:
    _logger.debug("codecarbon adapter not configured")
