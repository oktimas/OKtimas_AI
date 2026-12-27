"""openai-cs-agents integration for OKTIMAS.

openai-cs-agents (unverified) [1525] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/openai-cs-agents-demo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENAI_CS_AGENTS_DEMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAI_CS_AGENTS_DEMO_ENDPOINT = _val
        break
_OPENAI_CS_AGENTS_DEMO_AVAILABLE = bool(_OPENAI_CS_AGENTS_DEMO_ENDPOINT)
_OPENAI_CS_AGENTS_DEMO_IMPORT_ERROR = None if _OPENAI_CS_AGENTS_DEMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openai-cs-agents adapter"
)


_logger = logging.getLogger("oktimas.openai_cs_agents_demo")


def is_openai_cs_agents_demo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAI_CS_AGENTS_DEMO_AVAILABLE


def openai_cs_agents_demo_memory_add(text: str, namespace: str = "openai_cs_agents_demo") -> str:
    """Store a note in the OKTIMAS memory layer under the openai-cs-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_cs_agents_demo_memory_search(query: str, namespace: str = "openai_cs_agents_demo", k: int = 3) -> list:
    """Search OKTIMAS memory for openai-cs-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_cs_agents_demo_get_info() -> dict:
    """Return openai-cs-agents integration info for discovery/registry."""
    return {
        "name": "openai-cs-agents",
        "repo": "https://github.com/openai/openai-cs-agents-demo",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENAI_CS_AGENTS_DEMO_AVAILABLE,
        "load_error": _OPENAI_CS_AGENTS_DEMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openai_cs_agents_demo_available",
            "openai_cs_agents_demo_memory_add",
            "openai_cs_agents_demo_memory_search",
        ],
    }


__all__ = [
    "is_openai_cs_agents_demo_available",
    "openai_cs_agents_demo_memory_add",
    "openai_cs_agents_demo_memory_search",
    "openai_cs_agents_demo_get_info",
]

if _OPENAI_CS_AGENTS_DEMO_AVAILABLE:
    _logger.info("openai-cs-agents adapter configured")
else:
    _logger.debug("openai-cs-agents adapter not configured")
