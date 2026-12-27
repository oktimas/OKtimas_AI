"""glpi-project/glpi-agent integration for OKTIMAS.

glpi-project/glpi-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/glpi-project/glpi-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLPI_PROJECT_GLPI_AGENT_URL',)
_GLPI_PROJECT_GLPI_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLPI_PROJECT_GLPI_AGENT_ENDPOINT = _val
        break
_GLPI_PROJECT_GLPI_AGENT_AVAILABLE = bool(_GLPI_PROJECT_GLPI_AGENT_ENDPOINT)
_GLPI_PROJECT_GLPI_AGENT_IMPORT_ERROR = None if _GLPI_PROJECT_GLPI_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the glpi-project/glpi-agent adapter"
)


_logger = logging.getLogger("oktimas.glpi_project_glpi_agent")


def is_glpi_project_glpi_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLPI_PROJECT_GLPI_AGENT_AVAILABLE


def glpi_project_glpi_agent_memory_add(text: str, namespace: str = "glpi_project_glpi_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the glpi-project/glpi-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glpi_project_glpi_agent_memory_search(query: str, namespace: str = "glpi_project_glpi_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for glpi-project/glpi-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glpi_project_glpi_agent_get_info() -> dict:
    """Return glpi-project/glpi-agent integration info for discovery/registry."""
    return {
        "name": "glpi-project/glpi-agent",
        "repo": "https://github.com/glpi-project/glpi-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLPI_PROJECT_GLPI_AGENT_AVAILABLE,
        "load_error": _GLPI_PROJECT_GLPI_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glpi_project_glpi_agent_available",
            "glpi_project_glpi_agent_memory_add",
            "glpi_project_glpi_agent_memory_search",
        ],
    }


__all__ = [
    "is_glpi_project_glpi_agent_available",
    "glpi_project_glpi_agent_memory_add",
    "glpi_project_glpi_agent_memory_search",
    "glpi_project_glpi_agent_get_info",
]

if _GLPI_PROJECT_GLPI_AGENT_AVAILABLE:
    _logger.info("glpi-project/glpi-agent adapter configured")
else:
    _logger.debug("glpi-project/glpi-agent adapter not configured")
