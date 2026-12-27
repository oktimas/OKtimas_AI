"""Qwen-Agent integration for OKTIMAS.

Qwen-Agent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qwenlm/qwen-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWENLM_QWEN_AGENT_URL',)
_QWENLM_QWEN_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWENLM_QWEN_AGENT_ENDPOINT = _val
        break
_QWENLM_QWEN_AGENT_AVAILABLE = bool(_QWENLM_QWEN_AGENT_ENDPOINT)
_QWENLM_QWEN_AGENT_IMPORT_ERROR = None if _QWENLM_QWEN_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen-Agent adapter"
)


_logger = logging.getLogger("oktimas.qwenlm_qwen_agent")


def is_qwenlm_qwen_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWENLM_QWEN_AGENT_AVAILABLE


def qwenlm_qwen_agent_memory_add(text: str, namespace: str = "qwenlm_qwen_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwenlm_qwen_agent_memory_search(query: str, namespace: str = "qwenlm_qwen_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwenlm_qwen_agent_get_info() -> dict:
    """Return Qwen-Agent integration info for discovery/registry."""
    return {
        "name": "Qwen-Agent",
        "repo": "https://github.com/qwenlm/qwen-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QWENLM_QWEN_AGENT_AVAILABLE,
        "load_error": _QWENLM_QWEN_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwenlm_qwen_agent_available",
            "qwenlm_qwen_agent_memory_add",
            "qwenlm_qwen_agent_memory_search",
        ],
    }


__all__ = [
    "is_qwenlm_qwen_agent_available",
    "qwenlm_qwen_agent_memory_add",
    "qwenlm_qwen_agent_memory_search",
    "qwenlm_qwen_agent_get_info",
]

if _QWENLM_QWEN_AGENT_AVAILABLE:
    _logger.info("Qwen-Agent adapter configured")
else:
    _logger.debug("Qwen-Agent adapter not configured")
