"""solace-agent-mesh integration for OKTIMAS.

solace-agent-mesh (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/solaceproducts/solace-agent-mesh

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOLACEPRODUCTS_SOLACE_AGENT_MESH_URL',)
_SOLACEPRODUCTS_SOLACE_AGENT_MESH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLACEPRODUCTS_SOLACE_AGENT_MESH_ENDPOINT = _val
        break
_SOLACEPRODUCTS_SOLACE_AGENT_MESH_AVAILABLE = bool(_SOLACEPRODUCTS_SOLACE_AGENT_MESH_ENDPOINT)
_SOLACEPRODUCTS_SOLACE_AGENT_MESH_IMPORT_ERROR = None if _SOLACEPRODUCTS_SOLACE_AGENT_MESH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the solace-agent-mesh adapter"
)


_logger = logging.getLogger("oktimas.solaceproducts_solace_agent_mesh")


def is_solaceproducts_solace_agent_mesh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLACEPRODUCTS_SOLACE_AGENT_MESH_AVAILABLE


def solaceproducts_solace_agent_mesh_memory_add(text: str, namespace: str = "solaceproducts_solace_agent_mesh") -> str:
    """Store a note in the OKTIMAS memory layer under the solace-agent-mesh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solaceproducts_solace_agent_mesh_memory_search(query: str, namespace: str = "solaceproducts_solace_agent_mesh", k: int = 3) -> list:
    """Search OKTIMAS memory for solace-agent-mesh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solaceproducts_solace_agent_mesh_get_info() -> dict:
    """Return solace-agent-mesh integration info for discovery/registry."""
    return {
        "name": "solace-agent-mesh",
        "repo": "https://github.com/solaceproducts/solace-agent-mesh",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SOLACEPRODUCTS_SOLACE_AGENT_MESH_AVAILABLE,
        "load_error": _SOLACEPRODUCTS_SOLACE_AGENT_MESH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solaceproducts_solace_agent_mesh_available",
            "solaceproducts_solace_agent_mesh_memory_add",
            "solaceproducts_solace_agent_mesh_memory_search",
        ],
    }


__all__ = [
    "is_solaceproducts_solace_agent_mesh_available",
    "solaceproducts_solace_agent_mesh_memory_add",
    "solaceproducts_solace_agent_mesh_memory_search",
    "solaceproducts_solace_agent_mesh_get_info",
]

if _SOLACEPRODUCTS_SOLACE_AGENT_MESH_AVAILABLE:
    _logger.info("solace-agent-mesh adapter configured")
else:
    _logger.debug("solace-agent-mesh adapter not configured")
