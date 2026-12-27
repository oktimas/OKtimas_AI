"""n8n-workflow-builder integration for OKTIMAS.

n8n-workflow-builder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/makafeli/n8n-workflow-builder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('N8N_WORKFLOW_BUILDER_URL',)
_N8N_WORKFLOW_BUILDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _N8N_WORKFLOW_BUILDER_ENDPOINT = _val
        break
_N8N_WORKFLOW_BUILDER_AVAILABLE = bool(_N8N_WORKFLOW_BUILDER_ENDPOINT)
_N8N_WORKFLOW_BUILDER_IMPORT_ERROR = None if _N8N_WORKFLOW_BUILDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the n8n-workflow-builder adapter"
)


_logger = logging.getLogger("oktimas.n8n_workflow_builder")


def is_n8n_workflow_builder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _N8N_WORKFLOW_BUILDER_AVAILABLE


def n8n_workflow_builder_memory_add(text: str, namespace: str = "n8n_workflow_builder") -> str:
    """Store a note in the OKTIMAS memory layer under the n8n-workflow-builder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def n8n_workflow_builder_memory_search(query: str, namespace: str = "n8n_workflow_builder", k: int = 3) -> list:
    """Search OKTIMAS memory for n8n-workflow-builder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def n8n_workflow_builder_get_info() -> dict:
    """Return n8n-workflow-builder integration info for discovery/registry."""
    return {
        "name": "n8n-workflow-builder",
        "repo": "https://github.com/makafeli/n8n-workflow-builder",
        "license": "unverified",
        "kind": "adapter",
        "available": _N8N_WORKFLOW_BUILDER_AVAILABLE,
        "load_error": _N8N_WORKFLOW_BUILDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_n8n_workflow_builder_available",
            "n8n_workflow_builder_memory_add",
            "n8n_workflow_builder_memory_search",
        ],
    }


__all__ = [
    "is_n8n_workflow_builder_available",
    "n8n_workflow_builder_memory_add",
    "n8n_workflow_builder_memory_search",
    "n8n_workflow_builder_get_info",
]

if _N8N_WORKFLOW_BUILDER_AVAILABLE:
    _logger.info("n8n-workflow-builder adapter configured")
else:
    _logger.debug("n8n-workflow-builder adapter not configured")
