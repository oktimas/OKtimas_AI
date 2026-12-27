"""ZenML integration for OKTIMAS.

ZenML (Apache-2.0) [B329] — optional Python package bridge with OKTIMAS memory.
https://github.com/zenml-io/zenml

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ZENML_AVAILABLE = False
_ZENML_IMPORT_ERROR = None
try:
    import zenml  # type: ignore
    _ZENML_AVAILABLE = True
    _ZENML_IMPORT_ERROR = None
except Exception as exc:
    _ZENML_AVAILABLE = False
    _ZENML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.zenml")
_ENV_REQUIRED = ()


def is_zenml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ZENML_AVAILABLE


def zenml_memory_add(text: str, namespace: str = "zenml") -> str:
    """Store a note in the OKTIMAS memory layer under the ZenML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zenml_memory_search(query: str, namespace: str = "zenml", k: int = 3) -> list:
    """Search OKTIMAS memory for ZenML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zenml_get_info() -> dict:
    """Return ZenML integration info for discovery/registry."""
    info = {
        "name": "ZenML",
        "repo": "https://github.com/zenml-io/zenml",
        "license": "Apache-2.0",
        "package": "zenml",
        "available": _ZENML_AVAILABLE,
        "load_error": _ZENML_IMPORT_ERROR,
        "capabilities": [
            "is_zenml_available",
            "zenml_memory_add",
            "zenml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_zenml_available",
    "zenml_memory_add",
    "zenml_memory_search",
    "zenml_get_info",
]

if _ZENML_AVAILABLE:
    _logger.info("ZenML integration loaded")
else:
    _logger.debug("ZenML not available - no-op bridge")
