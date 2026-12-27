"""iris integration for OKTIMAS.

iris (license BSD-3-Clause) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scitools/iris

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCITOOLS_IRIS_URL',)
_SCITOOLS_IRIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCITOOLS_IRIS_ENDPOINT = _val
        break
_SCITOOLS_IRIS_AVAILABLE = bool(_SCITOOLS_IRIS_ENDPOINT)
_SCITOOLS_IRIS_IMPORT_ERROR = None if _SCITOOLS_IRIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iris adapter"
)


_logger = logging.getLogger("oktimas.scitools_iris")


def is_scitools_iris_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCITOOLS_IRIS_AVAILABLE


def scitools_iris_memory_add(text: str, namespace: str = "scitools_iris") -> str:
    """Store a note in the OKTIMAS memory layer under the iris namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scitools_iris_memory_search(query: str, namespace: str = "scitools_iris", k: int = 3) -> list:
    """Search OKTIMAS memory for iris notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scitools_iris_get_info() -> dict:
    """Return iris integration info for discovery/registry."""
    return {
        "name": "iris",
        "repo": "https://github.com/scitools/iris",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _SCITOOLS_IRIS_AVAILABLE,
        "load_error": _SCITOOLS_IRIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scitools_iris_available",
            "scitools_iris_memory_add",
            "scitools_iris_memory_search",
        ],
    }


__all__ = [
    "is_scitools_iris_available",
    "scitools_iris_memory_add",
    "scitools_iris_memory_search",
    "scitools_iris_get_info",
]

if _SCITOOLS_IRIS_AVAILABLE:
    _logger.info("iris adapter configured")
else:
    _logger.debug("iris adapter not configured")
