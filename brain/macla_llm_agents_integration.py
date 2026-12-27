"""MACLA-LLM-Agents integration for OKTIMAS.

MACLA-LLM-Agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/s-forouzandeh/macla-llm-agents-aamas-conference

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MACLA_LLM_AGENTS_URL',)
_MACLA_LLM_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACLA_LLM_AGENTS_ENDPOINT = _val
        break
_MACLA_LLM_AGENTS_AVAILABLE = bool(_MACLA_LLM_AGENTS_ENDPOINT)
_MACLA_LLM_AGENTS_IMPORT_ERROR = None if _MACLA_LLM_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MACLA-LLM-Agents adapter"
)


_logger = logging.getLogger("oktimas.macla_llm_agents")


def is_macla_llm_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACLA_LLM_AGENTS_AVAILABLE


def macla_llm_agents_memory_add(text: str, namespace: str = "macla_llm_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the MACLA-LLM-Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def macla_llm_agents_memory_search(query: str, namespace: str = "macla_llm_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for MACLA-LLM-Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def macla_llm_agents_get_info() -> dict:
    """Return MACLA-LLM-Agents integration info for discovery/registry."""
    return {
        "name": "MACLA-LLM-Agents",
        "repo": "https://github.com/s-forouzandeh/macla-llm-agents-aamas-conference",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACLA_LLM_AGENTS_AVAILABLE,
        "load_error": _MACLA_LLM_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_macla_llm_agents_available",
            "macla_llm_agents_memory_add",
            "macla_llm_agents_memory_search",
        ],
    }


__all__ = [
    "is_macla_llm_agents_available",
    "macla_llm_agents_memory_add",
    "macla_llm_agents_memory_search",
    "macla_llm_agents_get_info",
]

if _MACLA_LLM_AGENTS_AVAILABLE:
    _logger.info("MACLA-LLM-Agents adapter configured")
else:
    _logger.debug("MACLA-LLM-Agents adapter not configured")
