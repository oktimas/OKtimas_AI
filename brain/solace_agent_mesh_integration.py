"""Solace Agent Mesh integration for OKTIMAS.

Solace Agent Mesh (Apache Software License) [229] — optional Python package bridge with OKTIMAS memory.
https://github.com/SolaceProducts/solace-agent-mesh

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SOLACE_AGENT_MESH_AVAILABLE = False
_SOLACE_AGENT_MESH_IMPORT_ERROR = None
try:
    import solace_agent_mesh  # type: ignore
    _SOLACE_AGENT_MESH_AVAILABLE = True
    _SOLACE_AGENT_MESH_IMPORT_ERROR = None
except BaseException as exc:
    _SOLACE_AGENT_MESH_AVAILABLE = False
    _SOLACE_AGENT_MESH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.solace_agent_mesh")
_ENV_REQUIRED = ('SOLACE_AGENT_MESH_URL',)


def is_solace_agent_mesh_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SOLACE_AGENT_MESH_AVAILABLE


def solace_agent_mesh_memory_add(text: str, namespace: str = "solace_agent_mesh") -> str:
    """Store a note in the OKTIMAS memory layer under the Solace Agent Mesh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solace_agent_mesh_memory_search(query: str, namespace: str = "solace_agent_mesh", k: int = 3) -> list:
    """Search OKTIMAS memory for Solace Agent Mesh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solace_agent_mesh_get_info() -> dict:
    """Return Solace Agent Mesh integration info for discovery/registry."""
    info = {
        "name": "Solace Agent Mesh",
        "repo": "https://github.com/SolaceProducts/solace-agent-mesh",
        "license": "Apache Software License",
        "package": "solace-agent-mesh",
        "available": _SOLACE_AGENT_MESH_AVAILABLE,
        "load_error": _SOLACE_AGENT_MESH_IMPORT_ERROR,
        "capabilities": [
            "is_solace_agent_mesh_available",
            "solace_agent_mesh_memory_add",
            "solace_agent_mesh_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_solace_agent_mesh_available",
    "solace_agent_mesh_memory_add",
    "solace_agent_mesh_memory_search",
    "solace_agent_mesh_get_info",
]

if _SOLACE_AGENT_MESH_AVAILABLE:
    _logger.info("Solace Agent Mesh integration loaded")
else:
    _logger.debug("Solace Agent Mesh not available - no-op bridge")
