"""SageMath integration for OKTIMAS.

SageMath (unverified) [1056] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sagemath/sage

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SAGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAGE_ENDPOINT = _val
        break
_SAGE_AVAILABLE = bool(_SAGE_ENDPOINT)
_SAGE_IMPORT_ERROR = None if _SAGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SageMath adapter"
)


_logger = logging.getLogger("oktimas.sage")


def is_sage_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAGE_AVAILABLE


def sage_memory_add(text: str, namespace: str = "sage") -> str:
    """Store a note in the OKTIMAS memory layer under the SageMath namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sage_memory_search(query: str, namespace: str = "sage", k: int = 3) -> list:
    """Search OKTIMAS memory for SageMath notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sage_get_info() -> dict:
    """Return SageMath integration info for discovery/registry."""
    return {
        "name": "SageMath",
        "repo": "https://github.com/sagemath/sage",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAGE_AVAILABLE,
        "load_error": _SAGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sage_available",
            "sage_memory_add",
            "sage_memory_search",
        ],
    }


__all__ = [
    "is_sage_available",
    "sage_memory_add",
    "sage_memory_search",
    "sage_get_info",
]

if _SAGE_AVAILABLE:
    _logger.info("SageMath adapter configured")
else:
    _logger.debug("SageMath adapter not configured")
