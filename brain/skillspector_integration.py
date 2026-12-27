"""SkillSpector integration for OKTIMAS.

SkillSpector (Apache-2.0) [12] — optional Python package bridge with OKTIMAS memory.
https://github.com/NVIDIA/SkillSpector

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SKILLSPECTOR_AVAILABLE = False
_SKILLSPECTOR_IMPORT_ERROR = None
try:
    import skillspector  # type: ignore
    _SKILLSPECTOR_AVAILABLE = True
    _SKILLSPECTOR_IMPORT_ERROR = None
except BaseException as exc:
    _SKILLSPECTOR_AVAILABLE = False
    _SKILLSPECTOR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.skillspector")
_ENV_REQUIRED = ('SKILLSPECTOR_URL',)


def is_skillspector_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SKILLSPECTOR_AVAILABLE


def skillspector_memory_add(text: str, namespace: str = "skillspector") -> str:
    """Store a note in the OKTIMAS memory layer under the SkillSpector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skillspector_memory_search(query: str, namespace: str = "skillspector", k: int = 3) -> list:
    """Search OKTIMAS memory for SkillSpector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skillspector_get_info() -> dict:
    """Return SkillSpector integration info for discovery/registry."""
    info = {
        "name": "SkillSpector",
        "repo": "https://github.com/NVIDIA/SkillSpector",
        "license": "Apache-2.0",
        "package": "skillspector",
        "available": _SKILLSPECTOR_AVAILABLE,
        "load_error": _SKILLSPECTOR_IMPORT_ERROR,
        "capabilities": [
            "is_skillspector_available",
            "skillspector_memory_add",
            "skillspector_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_skillspector_available",
    "skillspector_memory_add",
    "skillspector_memory_search",
    "skillspector_get_info",
]

if _SKILLSPECTOR_AVAILABLE:
    _logger.info("SkillSpector integration loaded")
else:
    _logger.debug("SkillSpector not available - no-op bridge")
