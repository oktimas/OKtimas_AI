"""OpenLLM integration for OKTIMAS.

OpenLLM (Apache-2.0) [68] — optional Python package bridge with OKTIMAS memory.
https://github.com/bentoml/OpenLLM

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENLLM_I_AVAILABLE = False
_OPENLLM_I_IMPORT_ERROR = None
try:
    import openllm  # type: ignore
    _OPENLLM_I_AVAILABLE = True
    _OPENLLM_I_IMPORT_ERROR = None
except BaseException as exc:
    _OPENLLM_I_AVAILABLE = False
    _OPENLLM_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openllm_i")
_ENV_REQUIRED = ('OPENLLM_I_URL',)


def is_openllm_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENLLM_I_AVAILABLE


def openllm_i_memory_add(text: str, namespace: str = "openllm_i") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenLLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openllm_i_memory_search(query: str, namespace: str = "openllm_i", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenLLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openllm_i_get_info() -> dict:
    """Return OpenLLM integration info for discovery/registry."""
    info = {
        "name": "OpenLLM",
        "repo": "https://github.com/bentoml/OpenLLM",
        "license": "Apache-2.0",
        "package": "openllm",
        "available": _OPENLLM_I_AVAILABLE,
        "load_error": _OPENLLM_I_IMPORT_ERROR,
        "capabilities": [
            "is_openllm_i_available",
            "openllm_i_memory_add",
            "openllm_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openllm_i_available",
    "openllm_i_memory_add",
    "openllm_i_memory_search",
    "openllm_i_get_info",
]

if _OPENLLM_I_AVAILABLE:
    _logger.info("OpenLLM integration loaded")
else:
    _logger.debug("OpenLLM not available - no-op bridge")
