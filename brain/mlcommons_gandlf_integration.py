"""mlcommons/GaNDLF integration for OKTIMAS.

mlcommons/GaNDLF (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mlcommons/GaNDLF

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLCOMMONS_GANDLF_URL',)
_MLCOMMONS_GANDLF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLCOMMONS_GANDLF_ENDPOINT = _val
        break
_MLCOMMONS_GANDLF_AVAILABLE = bool(_MLCOMMONS_GANDLF_ENDPOINT)
_MLCOMMONS_GANDLF_IMPORT_ERROR = None if _MLCOMMONS_GANDLF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlcommons/GaNDLF adapter"
)


_logger = logging.getLogger("oktimas.mlcommons_gandlf")


def is_mlcommons_gandlf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLCOMMONS_GANDLF_AVAILABLE


def mlcommons_gandlf_memory_add(text: str, namespace: str = "mlcommons_gandlf") -> str:
    """Store a note in the OKTIMAS memory layer under the mlcommons/GaNDLF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlcommons_gandlf_memory_search(query: str, namespace: str = "mlcommons_gandlf", k: int = 3) -> list:
    """Search OKTIMAS memory for mlcommons/GaNDLF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlcommons_gandlf_get_info() -> dict:
    """Return mlcommons/GaNDLF integration info for discovery/registry."""
    return {
        "name": "mlcommons/GaNDLF",
        "repo": "https://github.com/mlcommons/GaNDLF",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLCOMMONS_GANDLF_AVAILABLE,
        "load_error": _MLCOMMONS_GANDLF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlcommons_gandlf_available",
            "mlcommons_gandlf_memory_add",
            "mlcommons_gandlf_memory_search",
        ],
    }


__all__ = [
    "is_mlcommons_gandlf_available",
    "mlcommons_gandlf_memory_add",
    "mlcommons_gandlf_memory_search",
    "mlcommons_gandlf_get_info",
]

if _MLCOMMONS_GANDLF_AVAILABLE:
    _logger.info("mlcommons/GaNDLF adapter configured")
else:
    _logger.debug("mlcommons/GaNDLF adapter not configured")
