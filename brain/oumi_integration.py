"""oumi integration for OKTIMAS.

oumi (Apache-2.0) [42] — optional Python package bridge with OKTIMAS memory.
https://github.com/oumi-ai/oumi

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OUMI_AVAILABLE = False
_OUMI_IMPORT_ERROR = None
try:
    import oumi  # type: ignore
    _OUMI_AVAILABLE = True
    _OUMI_IMPORT_ERROR = None
except BaseException as exc:
    _OUMI_AVAILABLE = False
    _OUMI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.oumi")
_ENV_REQUIRED = ('OUMI_URL',)


def is_oumi_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OUMI_AVAILABLE


def oumi_memory_add(text: str, namespace: str = "oumi") -> str:
    """Store a note in the OKTIMAS memory layer under the oumi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oumi_memory_search(query: str, namespace: str = "oumi", k: int = 3) -> list:
    """Search OKTIMAS memory for oumi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oumi_get_info() -> dict:
    """Return oumi integration info for discovery/registry."""
    info = {
        "name": "oumi",
        "repo": "https://github.com/oumi-ai/oumi",
        "license": "Apache-2.0",
        "package": "oumi",
        "available": _OUMI_AVAILABLE,
        "load_error": _OUMI_IMPORT_ERROR,
        "capabilities": [
            "is_oumi_available",
            "oumi_memory_add",
            "oumi_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_oumi_available",
    "oumi_memory_add",
    "oumi_memory_search",
    "oumi_get_info",
]

if _OUMI_AVAILABLE:
    _logger.info("oumi integration loaded")
else:
    _logger.debug("oumi not available - no-op bridge")
