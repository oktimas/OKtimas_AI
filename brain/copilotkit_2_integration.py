"""copilotkit integration for OKTIMAS.

copilotkit (MIT) [1440] — optional Python package bridge with OKTIMAS memory.
https://github.com/CopilotKit/CopilotKit

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_COPILOTKIT_2_AVAILABLE = False
_COPILOTKIT_2_IMPORT_ERROR = None
try:
    import copilotkit  # type: ignore
    _COPILOTKIT_2_AVAILABLE = True
    _COPILOTKIT_2_IMPORT_ERROR = None
except BaseException as exc:
    _COPILOTKIT_2_AVAILABLE = False
    _COPILOTKIT_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.copilotkit_2")
_ENV_REQUIRED = ()


def is_copilotkit_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _COPILOTKIT_2_AVAILABLE


def copilotkit_2_memory_add(text: str, namespace: str = "copilotkit_2") -> str:
    """Store a note in the OKTIMAS memory layer under the copilotkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def copilotkit_2_memory_search(query: str, namespace: str = "copilotkit_2", k: int = 3) -> list:
    """Search OKTIMAS memory for copilotkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def copilotkit_2_get_info() -> dict:
    """Return copilotkit integration info for discovery/registry."""
    info = {
        "name": "copilotkit",
        "repo": "https://github.com/CopilotKit/CopilotKit",
        "license": "MIT",
        "package": "copilotkit",
        "available": _COPILOTKIT_2_AVAILABLE,
        "load_error": _COPILOTKIT_2_IMPORT_ERROR,
        "capabilities": [
            "is_copilotkit_2_available",
            "copilotkit_2_memory_add",
            "copilotkit_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_copilotkit_2_available",
    "copilotkit_2_memory_add",
    "copilotkit_2_memory_search",
    "copilotkit_2_get_info",
]

if _COPILOTKIT_2_AVAILABLE:
    _logger.info("copilotkit integration loaded")
else:
    _logger.debug("copilotkit not available - no-op bridge")
