"""Local Deep Researcher integration for OKTIMAS.

Local Deep Researcher (MIT) [B56] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/local-deep-researcher

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LDR_DIR',)
_LOCAL_DEEP_RESEARCHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCAL_DEEP_RESEARCHER_ENDPOINT = _val
        break
_LOCAL_DEEP_RESEARCHER_AVAILABLE = bool(_LOCAL_DEEP_RESEARCHER_ENDPOINT)
_LOCAL_DEEP_RESEARCHER_IMPORT_ERROR = None if _LOCAL_DEEP_RESEARCHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Local Deep Researcher adapter"
)


_logger = logging.getLogger("oktimas.local_deep_researcher")


def is_local_deep_researcher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCAL_DEEP_RESEARCHER_AVAILABLE


def local_deep_researcher_memory_add(text: str, namespace: str = "local_deep_researcher") -> str:
    """Store a note in the OKTIMAS memory layer under the Local Deep Researcher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def local_deep_researcher_memory_search(query: str, namespace: str = "local_deep_researcher", k: int = 3) -> list:
    """Search OKTIMAS memory for Local Deep Researcher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def local_deep_researcher_get_info() -> dict:
    """Return Local Deep Researcher integration info for discovery/registry."""
    return {
        "name": "Local Deep Researcher",
        "repo": "https://github.com/langchain-ai/local-deep-researcher",
        "license": "MIT",
        "kind": "adapter",
        "available": _LOCAL_DEEP_RESEARCHER_AVAILABLE,
        "load_error": _LOCAL_DEEP_RESEARCHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_local_deep_researcher_available",
            "local_deep_researcher_memory_add",
            "local_deep_researcher_memory_search",
        ],
    }


__all__ = [
    "is_local_deep_researcher_available",
    "local_deep_researcher_memory_add",
    "local_deep_researcher_memory_search",
    "local_deep_researcher_get_info",
]

if _LOCAL_DEEP_RESEARCHER_AVAILABLE:
    _logger.info("Local Deep Researcher adapter configured")
else:
    _logger.debug("Local Deep Researcher adapter not configured")
