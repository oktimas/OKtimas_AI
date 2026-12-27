"""agentscope-java integration for OKTIMAS.

agentscope-java (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentscope-ai/agentscope-java

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTSCOPE_AI_AGENTSCOPE_JAVA_URL',)
_AGENTSCOPE_AI_AGENTSCOPE_JAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTSCOPE_AI_AGENTSCOPE_JAVA_ENDPOINT = _val
        break
_AGENTSCOPE_AI_AGENTSCOPE_JAVA_AVAILABLE = bool(_AGENTSCOPE_AI_AGENTSCOPE_JAVA_ENDPOINT)
_AGENTSCOPE_AI_AGENTSCOPE_JAVA_IMPORT_ERROR = None if _AGENTSCOPE_AI_AGENTSCOPE_JAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentscope-java adapter"
)


_logger = logging.getLogger("oktimas.agentscope_ai_agentscope_java")


def is_agentscope_ai_agentscope_java_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTSCOPE_AI_AGENTSCOPE_JAVA_AVAILABLE


def agentscope_ai_agentscope_java_memory_add(text: str, namespace: str = "agentscope_ai_agentscope_java") -> str:
    """Store a note in the OKTIMAS memory layer under the agentscope-java namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentscope_ai_agentscope_java_memory_search(query: str, namespace: str = "agentscope_ai_agentscope_java", k: int = 3) -> list:
    """Search OKTIMAS memory for agentscope-java notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentscope_ai_agentscope_java_get_info() -> dict:
    """Return agentscope-java integration info for discovery/registry."""
    return {
        "name": "agentscope-java",
        "repo": "https://github.com/agentscope-ai/agentscope-java",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTSCOPE_AI_AGENTSCOPE_JAVA_AVAILABLE,
        "load_error": _AGENTSCOPE_AI_AGENTSCOPE_JAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentscope_ai_agentscope_java_available",
            "agentscope_ai_agentscope_java_memory_add",
            "agentscope_ai_agentscope_java_memory_search",
        ],
    }


__all__ = [
    "is_agentscope_ai_agentscope_java_available",
    "agentscope_ai_agentscope_java_memory_add",
    "agentscope_ai_agentscope_java_memory_search",
    "agentscope_ai_agentscope_java_get_info",
]

if _AGENTSCOPE_AI_AGENTSCOPE_JAVA_AVAILABLE:
    _logger.info("agentscope-java adapter configured")
else:
    _logger.debug("agentscope-java adapter not configured")
