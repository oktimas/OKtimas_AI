"""AutoGluon integration for OKTIMAS.

AutoGluon (Apache-2.0) [B344] — optional Python package bridge with OKTIMAS memory.
https://github.com/autogluon/autogluon

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AUTOGLUON_AVAILABLE = False
_AUTOGLUON_IMPORT_ERROR = None
try:
    import autogluon  # type: ignore
    _AUTOGLUON_AVAILABLE = True
    _AUTOGLUON_IMPORT_ERROR = None
except Exception as exc:
    _AUTOGLUON_AVAILABLE = False
    _AUTOGLUON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.autogluon")
_ENV_REQUIRED = ()


def is_autogluon_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AUTOGLUON_AVAILABLE


def autogluon_memory_add(text: str, namespace: str = "autogluon") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoGluon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autogluon_memory_search(query: str, namespace: str = "autogluon", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoGluon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autogluon_get_info() -> dict:
    """Return AutoGluon integration info for discovery/registry."""
    info = {
        "name": "AutoGluon",
        "repo": "https://github.com/autogluon/autogluon",
        "license": "Apache-2.0",
        "package": "autogluon",
        "available": _AUTOGLUON_AVAILABLE,
        "load_error": _AUTOGLUON_IMPORT_ERROR,
        "capabilities": [
            "is_autogluon_available",
            "autogluon_memory_add",
            "autogluon_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_autogluon_available",
    "autogluon_memory_add",
    "autogluon_memory_search",
    "autogluon_get_info",
]

if _AUTOGLUON_AVAILABLE:
    _logger.info("AutoGluon integration loaded")
else:
    _logger.debug("AutoGluon not available - no-op bridge")
