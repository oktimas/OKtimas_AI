"""agents integration for OKTIMAS.

agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiwaves-cn/agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIWAVES_CN_AGENTS_URL',)
_AIWAVES_CN_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIWAVES_CN_AGENTS_ENDPOINT = _val
        break
_AIWAVES_CN_AGENTS_AVAILABLE = bool(_AIWAVES_CN_AGENTS_ENDPOINT)
_AIWAVES_CN_AGENTS_IMPORT_ERROR = None if _AIWAVES_CN_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agents adapter"
)


_logger = logging.getLogger("oktimas.aiwaves_cn_agents")


def is_aiwaves_cn_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIWAVES_CN_AGENTS_AVAILABLE


def aiwaves_cn_agents_memory_add(text: str, namespace: str = "aiwaves_cn_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiwaves_cn_agents_memory_search(query: str, namespace: str = "aiwaves_cn_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiwaves_cn_agents_get_info() -> dict:
    """Return agents integration info for discovery/registry."""
    return {
        "name": "agents",
        "repo": "https://github.com/aiwaves-cn/agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIWAVES_CN_AGENTS_AVAILABLE,
        "load_error": _AIWAVES_CN_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aiwaves_cn_agents_available",
            "aiwaves_cn_agents_memory_add",
            "aiwaves_cn_agents_memory_search",
        ],
    }


__all__ = [
    "is_aiwaves_cn_agents_available",
    "aiwaves_cn_agents_memory_add",
    "aiwaves_cn_agents_memory_search",
    "aiwaves_cn_agents_get_info",
]

if _AIWAVES_CN_AGENTS_AVAILABLE:
    _logger.info("agents adapter configured")
else:
    _logger.debug("agents adapter not configured")
