"""Pathway LLM App integration for OKTIMAS.

Pathway LLM App (unverified) [427] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pathwaycom/serviette

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PATHWAY_LLM_APP_URL',)
_PATHWAY_LLM_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PATHWAY_LLM_APP_ENDPOINT = _val
        break
_PATHWAY_LLM_APP_AVAILABLE = bool(_PATHWAY_LLM_APP_ENDPOINT)
_PATHWAY_LLM_APP_IMPORT_ERROR = None if _PATHWAY_LLM_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pathway LLM App adapter"
)


_logger = logging.getLogger("oktimas.pathway_llm_app")


def is_pathway_llm_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PATHWAY_LLM_APP_AVAILABLE


def pathway_llm_app_memory_add(text: str, namespace: str = "pathway_llm_app") -> str:
    """Store a note in the OKTIMAS memory layer under the Pathway LLM App namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pathway_llm_app_memory_search(query: str, namespace: str = "pathway_llm_app", k: int = 3) -> list:
    """Search OKTIMAS memory for Pathway LLM App notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pathway_llm_app_get_info() -> dict:
    """Return Pathway LLM App integration info for discovery/registry."""
    return {
        "name": "Pathway LLM App",
        "repo": "https://github.com/pathwaycom/serviette",
        "license": "unverified",
        "kind": "adapter",
        "available": _PATHWAY_LLM_APP_AVAILABLE,
        "load_error": _PATHWAY_LLM_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pathway_llm_app_available",
            "pathway_llm_app_memory_add",
            "pathway_llm_app_memory_search",
        ],
    }


__all__ = [
    "is_pathway_llm_app_available",
    "pathway_llm_app_memory_add",
    "pathway_llm_app_memory_search",
    "pathway_llm_app_get_info",
]

if _PATHWAY_LLM_APP_AVAILABLE:
    _logger.info("Pathway LLM App adapter configured")
else:
    _logger.debug("Pathway LLM App adapter not configured")
