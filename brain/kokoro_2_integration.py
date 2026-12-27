"""hexgrad/kokoro integration for OKTIMAS.

hexgrad/kokoro (Apache Software License) [1074] — optional Python package bridge with OKTIMAS memory.
https://github.com/hexgrad/kokoro

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KOKORO_2_AVAILABLE = False
_KOKORO_2_IMPORT_ERROR = None
try:
    import kokoro  # type: ignore
    _KOKORO_2_AVAILABLE = True
    _KOKORO_2_IMPORT_ERROR = None
except BaseException as exc:
    _KOKORO_2_AVAILABLE = False
    _KOKORO_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kokoro_2")
_ENV_REQUIRED = ()


def is_kokoro_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KOKORO_2_AVAILABLE


def kokoro_2_memory_add(text: str, namespace: str = "kokoro_2") -> str:
    """Store a note in the OKTIMAS memory layer under the hexgrad/kokoro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kokoro_2_memory_search(query: str, namespace: str = "kokoro_2", k: int = 3) -> list:
    """Search OKTIMAS memory for hexgrad/kokoro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kokoro_2_get_info() -> dict:
    """Return hexgrad/kokoro integration info for discovery/registry."""
    info = {
        "name": "hexgrad/kokoro",
        "repo": "https://github.com/hexgrad/kokoro",
        "license": "Apache Software License",
        "package": "kokoro",
        "available": _KOKORO_2_AVAILABLE,
        "load_error": _KOKORO_2_IMPORT_ERROR,
        "capabilities": [
            "is_kokoro_2_available",
            "kokoro_2_memory_add",
            "kokoro_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kokoro_2_available",
    "kokoro_2_memory_add",
    "kokoro_2_memory_search",
    "kokoro_2_get_info",
]

if _KOKORO_2_AVAILABLE:
    _logger.info("hexgrad/kokoro integration loaded")
else:
    _logger.debug("hexgrad/kokoro not available - no-op bridge")
