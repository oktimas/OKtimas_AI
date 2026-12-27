"""BentoML integration for OKTIMAS.

BentoML (Apache-2.0) [336] — optional Python package bridge with OKTIMAS memory.
https://github.com/bentoml/BentoML

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BENTOML_AVAILABLE = False
_BENTOML_IMPORT_ERROR = None
try:
    import bentoml  # type: ignore
    _BENTOML_AVAILABLE = True
    _BENTOML_IMPORT_ERROR = None
except Exception as exc:
    _BENTOML_AVAILABLE = False
    _BENTOML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bentoml")
_ENV_REQUIRED = ()


def is_bentoml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BENTOML_AVAILABLE


def bentoml_memory_add(text: str, namespace: str = "bentoml") -> str:
    """Store a note in the OKTIMAS memory layer under the BentoML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bentoml_memory_search(query: str, namespace: str = "bentoml", k: int = 3) -> list:
    """Search OKTIMAS memory for BentoML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bentoml_get_info() -> dict:
    """Return BentoML integration info for discovery/registry."""
    info = {
        "name": "BentoML",
        "repo": "https://github.com/bentoml/BentoML",
        "license": "Apache-2.0",
        "package": "bentoml",
        "available": _BENTOML_AVAILABLE,
        "load_error": _BENTOML_IMPORT_ERROR,
        "capabilities": [
            "is_bentoml_available",
            "bentoml_memory_add",
            "bentoml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bentoml_available",
    "bentoml_memory_add",
    "bentoml_memory_search",
    "bentoml_get_info",
]

if _BENTOML_AVAILABLE:
    _logger.info("BentoML integration loaded")
else:
    _logger.debug("BentoML not available - no-op bridge")
