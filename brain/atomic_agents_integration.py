"""Atomic Agents integration for OKTIMAS.

Atomic Agents (MIT) [B18] — optional Python package bridge with OKTIMAS memory.
https://github.com/BrainBlend-AI/atomic-agents

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ATOMIC_AGENTS_AVAILABLE = False
_ATOMIC_AGENTS_IMPORT_ERROR = None
try:
    import atomic_agents  # type: ignore
    _ATOMIC_AGENTS_AVAILABLE = True
    _ATOMIC_AGENTS_IMPORT_ERROR = None
except Exception as exc:
    _ATOMIC_AGENTS_AVAILABLE = False
    _ATOMIC_AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.atomic_agents")
_ENV_REQUIRED = ()


def is_atomic_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ATOMIC_AGENTS_AVAILABLE


def atomic_agents_memory_add(text: str, namespace: str = "atomic_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Atomic Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atomic_agents_memory_search(query: str, namespace: str = "atomic_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Atomic Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atomic_agents_get_info() -> dict:
    """Return Atomic Agents integration info for discovery/registry."""
    info = {
        "name": "Atomic Agents",
        "repo": "https://github.com/BrainBlend-AI/atomic-agents",
        "license": "MIT",
        "package": "atomic-agents",
        "available": _ATOMIC_AGENTS_AVAILABLE,
        "load_error": _ATOMIC_AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_atomic_agents_available",
            "atomic_agents_memory_add",
            "atomic_agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_atomic_agents_available",
    "atomic_agents_memory_add",
    "atomic_agents_memory_search",
    "atomic_agents_get_info",
]

if _ATOMIC_AGENTS_AVAILABLE:
    _logger.info("Atomic Agents integration loaded")
else:
    _logger.debug("Atomic Agents not available - no-op bridge")
