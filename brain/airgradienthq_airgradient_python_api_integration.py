"""airgradienthq/airgradient-python-api integration for OKTIMAS.

airgradienthq/airgradient-python-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/airgradienthq/airgradient-python-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_URL',)
_AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_ENDPOINT = _val
        break
_AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_AVAILABLE = bool(_AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_ENDPOINT)
_AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_IMPORT_ERROR = None if _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the airgradienthq/airgradient-python-api adapter"
)


_logger = logging.getLogger("oktimas.airgradienthq_airgradient_python_api")


def is_airgradienthq_airgradient_python_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_AVAILABLE


def airgradienthq_airgradient_python_api_memory_add(text: str, namespace: str = "airgradienthq_airgradient_python_api") -> str:
    """Store a note in the OKTIMAS memory layer under the airgradienthq/airgradient-python-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def airgradienthq_airgradient_python_api_memory_search(query: str, namespace: str = "airgradienthq_airgradient_python_api", k: int = 3) -> list:
    """Search OKTIMAS memory for airgradienthq/airgradient-python-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def airgradienthq_airgradient_python_api_get_info() -> dict:
    """Return airgradienthq/airgradient-python-api integration info for discovery/registry."""
    return {
        "name": "airgradienthq/airgradient-python-api",
        "repo": "https://github.com/airgradienthq/airgradient-python-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_AVAILABLE,
        "load_error": _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_airgradienthq_airgradient_python_api_available",
            "airgradienthq_airgradient_python_api_memory_add",
            "airgradienthq_airgradient_python_api_memory_search",
        ],
    }


__all__ = [
    "is_airgradienthq_airgradient_python_api_available",
    "airgradienthq_airgradient_python_api_memory_add",
    "airgradienthq_airgradient_python_api_memory_search",
    "airgradienthq_airgradient_python_api_get_info",
]

if _AIRGRADIENTHQ_AIRGRADIENT_PYTHON_API_AVAILABLE:
    _logger.info("airgradienthq/airgradient-python-api adapter configured")
else:
    _logger.debug("airgradienthq/airgradient-python-api adapter not configured")
