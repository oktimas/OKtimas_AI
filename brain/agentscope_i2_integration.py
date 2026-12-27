"""agentscope integration for OKTIMAS.

agentscope (Apache-2.0) [13] — optional Python package bridge with OKTIMAS memory.
https://github.com/agentscope-ai/agentscope

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTSCOPE_I2_AVAILABLE = False
_AGENTSCOPE_I2_IMPORT_ERROR = None
try:
    import agentscope  # type: ignore
    _AGENTSCOPE_I2_AVAILABLE = True
    _AGENTSCOPE_I2_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTSCOPE_I2_AVAILABLE = False
    _AGENTSCOPE_I2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentscope_i2")
_ENV_REQUIRED = ('AGENTSCOPE_I2_URL',)


def is_agentscope_i2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTSCOPE_I2_AVAILABLE


def agentscope_i2_memory_add(text: str, namespace: str = "agentscope_i2") -> str:
    """Store a note in the OKTIMAS memory layer under the agentscope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentscope_i2_memory_search(query: str, namespace: str = "agentscope_i2", k: int = 3) -> list:
    """Search OKTIMAS memory for agentscope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentscope_i2_get_info() -> dict:
    """Return agentscope integration info for discovery/registry."""
    info = {
        "name": "agentscope",
        "repo": "https://github.com/agentscope-ai/agentscope",
        "license": "Apache-2.0",
        "package": "agentscope",
        "available": _AGENTSCOPE_I2_AVAILABLE,
        "load_error": _AGENTSCOPE_I2_IMPORT_ERROR,
        "capabilities": [
            "is_agentscope_i2_available",
            "agentscope_i2_memory_add",
            "agentscope_i2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentscope_i2_available",
    "agentscope_i2_memory_add",
    "agentscope_i2_memory_search",
    "agentscope_i2_get_info",
]

if _AGENTSCOPE_I2_AVAILABLE:
    _logger.info("agentscope integration loaded")
else:
    _logger.debug("agentscope not available - no-op bridge")
