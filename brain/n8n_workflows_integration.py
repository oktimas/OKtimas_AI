"""Zie619/n8n-workflows integration for OKTIMAS.

Zie619/n8n-workflows (MIT) [1627] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Zie619/n8n-workflows

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('N8N_WORKFLOWS_URL',)
_N8N_WORKFLOWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _N8N_WORKFLOWS_ENDPOINT = _val
        break
_N8N_WORKFLOWS_AVAILABLE = bool(_N8N_WORKFLOWS_ENDPOINT)
_N8N_WORKFLOWS_IMPORT_ERROR = None if _N8N_WORKFLOWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zie619/n8n-workflows adapter"
)


_logger = logging.getLogger("oktimas.n8n_workflows")


def is_n8n_workflows_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _N8N_WORKFLOWS_AVAILABLE


def n8n_workflows_memory_add(text: str, namespace: str = "n8n_workflows") -> str:
    """Store a note in the OKTIMAS memory layer under the Zie619/n8n-workflows namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def n8n_workflows_memory_search(query: str, namespace: str = "n8n_workflows", k: int = 3) -> list:
    """Search OKTIMAS memory for Zie619/n8n-workflows notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def n8n_workflows_get_info() -> dict:
    """Return Zie619/n8n-workflows integration info for discovery/registry."""
    return {
        "name": "Zie619/n8n-workflows",
        "repo": "https://github.com/Zie619/n8n-workflows",
        "license": "MIT",
        "kind": "adapter",
        "available": _N8N_WORKFLOWS_AVAILABLE,
        "load_error": _N8N_WORKFLOWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_n8n_workflows_available",
            "n8n_workflows_memory_add",
            "n8n_workflows_memory_search",
        ],
    }


__all__ = [
    "is_n8n_workflows_available",
    "n8n_workflows_memory_add",
    "n8n_workflows_memory_search",
    "n8n_workflows_get_info",
]

if _N8N_WORKFLOWS_AVAILABLE:
    _logger.info("Zie619/n8n-workflows adapter configured")
else:
    _logger.debug("Zie619/n8n-workflows adapter not configured")
