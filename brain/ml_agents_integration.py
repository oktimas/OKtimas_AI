"""ML-Agents integration for OKTIMAS.

Unity reinforcement learning toolkit.
https://github.com/Unity-Technologies/ml-agents

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ML_AGENTS_AVAILABLE = False
_ML_AGENTS_IMPORT_ERROR = None
try:
    import mlagents  # type: ignore
    _ML_AGENTS_AVAILABLE = True
    _ML_AGENTS_IMPORT_ERROR = None
except Exception as exc:
    _ML_AGENTS_AVAILABLE = False
    _ML_AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ml_agents")
_ENV_REQUIRED = ()


def is_ml_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ML_AGENTS_AVAILABLE


def ml_agents_memory_add(text: str, namespace: str = "ml_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the ML-Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_agents_memory_search(query: str, namespace: str = "ml_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for ML-Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_agents_get_info() -> dict:
    """Return ML-Agents integration info for discovery/registry."""
    info = {
        "name": "ML-Agents",
        "repo": "https://github.com/Unity-Technologies/ml-agents",
        "license": "Apache-2.0",
        "package": "mlagents",
        "available": _ML_AGENTS_AVAILABLE,
        "load_error": _ML_AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_ml_agents_available",
            "ml_agents_memory_add",
            "ml_agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ml_agents_available",
    "ml_agents_memory_add",
    "ml_agents_memory_search",
    "ml_agents_get_info",
]

if _ML_AGENTS_AVAILABLE:
    _logger.info("ML-Agents integration loaded")
else:
    _logger.debug("ML-Agents not available - no-op bridge")
