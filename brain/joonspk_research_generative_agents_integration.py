"""generative_agents integration for OKTIMAS.

generative_agents (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/joonspk-research/generative_agents

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOONSPK_RESEARCH_GENERATIVE_AGENTS_URL',)
_JOONSPK_RESEARCH_GENERATIVE_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOONSPK_RESEARCH_GENERATIVE_AGENTS_ENDPOINT = _val
        break
_JOONSPK_RESEARCH_GENERATIVE_AGENTS_AVAILABLE = bool(_JOONSPK_RESEARCH_GENERATIVE_AGENTS_ENDPOINT)
_JOONSPK_RESEARCH_GENERATIVE_AGENTS_IMPORT_ERROR = None if _JOONSPK_RESEARCH_GENERATIVE_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the generative_agents adapter"
)


_logger = logging.getLogger("oktimas.joonspk_research_generative_agents")


def is_joonspk_research_generative_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOONSPK_RESEARCH_GENERATIVE_AGENTS_AVAILABLE


def joonspk_research_generative_agents_memory_add(text: str, namespace: str = "joonspk_research_generative_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the generative_agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def joonspk_research_generative_agents_memory_search(query: str, namespace: str = "joonspk_research_generative_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for generative_agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def joonspk_research_generative_agents_get_info() -> dict:
    """Return generative_agents integration info for discovery/registry."""
    return {
        "name": "generative_agents",
        "repo": "https://github.com/joonspk-research/generative_agents",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JOONSPK_RESEARCH_GENERATIVE_AGENTS_AVAILABLE,
        "load_error": _JOONSPK_RESEARCH_GENERATIVE_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_joonspk_research_generative_agents_available",
            "joonspk_research_generative_agents_memory_add",
            "joonspk_research_generative_agents_memory_search",
        ],
    }


__all__ = [
    "is_joonspk_research_generative_agents_available",
    "joonspk_research_generative_agents_memory_add",
    "joonspk_research_generative_agents_memory_search",
    "joonspk_research_generative_agents_get_info",
]

if _JOONSPK_RESEARCH_GENERATIVE_AGENTS_AVAILABLE:
    _logger.info("generative_agents adapter configured")
else:
    _logger.debug("generative_agents adapter not configured")
