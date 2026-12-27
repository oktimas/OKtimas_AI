"""openai/openai-agents-python integration for OKTIMAS.

openai/openai-agents-python (MIT License) [1213] — optional Python package bridge with OKTIMAS memory.
https://github.com/openai/openai-agents-python

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENAI_AGENTS_PYTHON_AVAILABLE = False
_OPENAI_AGENTS_PYTHON_IMPORT_ERROR = None
try:
    import agents  # type: ignore
    _OPENAI_AGENTS_PYTHON_AVAILABLE = True
    _OPENAI_AGENTS_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _OPENAI_AGENTS_PYTHON_AVAILABLE = False
    _OPENAI_AGENTS_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openai_agents_python")
_ENV_REQUIRED = ()


def is_openai_agents_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENAI_AGENTS_PYTHON_AVAILABLE


def openai_agents_python_memory_add(text: str, namespace: str = "openai_agents_python") -> str:
    """Store a note in the OKTIMAS memory layer under the openai/openai-agents-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_agents_python_memory_search(query: str, namespace: str = "openai_agents_python", k: int = 3) -> list:
    """Search OKTIMAS memory for openai/openai-agents-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_agents_python_get_info() -> dict:
    """Return openai/openai-agents-python integration info for discovery/registry."""
    info = {
        "name": "openai/openai-agents-python",
        "repo": "https://github.com/openai/openai-agents-python",
        "license": "MIT License",
        "package": "openai-agents",
        "available": _OPENAI_AGENTS_PYTHON_AVAILABLE,
        "load_error": _OPENAI_AGENTS_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_openai_agents_python_available",
            "openai_agents_python_memory_add",
            "openai_agents_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openai_agents_python_available",
    "openai_agents_python_memory_add",
    "openai_agents_python_memory_search",
    "openai_agents_python_get_info",
]

if _OPENAI_AGENTS_PYTHON_AVAILABLE:
    _logger.info("openai/openai-agents-python integration loaded")
else:
    _logger.debug("openai/openai-agents-python not available - no-op bridge")
