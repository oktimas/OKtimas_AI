"""MS-Agent integration for OKTIMAS.

MS-Agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelscope/ms-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MS_AGENT_URL',)
_MS_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MS_AGENT_ENDPOINT = _val
        break
_MS_AGENT_AVAILABLE = bool(_MS_AGENT_ENDPOINT)
_MS_AGENT_IMPORT_ERROR = None if _MS_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MS-Agent adapter"
)


_logger = logging.getLogger("oktimas.ms_agent")


def is_ms_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MS_AGENT_AVAILABLE


def ms_agent_memory_add(text: str, namespace: str = "ms_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the MS-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ms_agent_memory_search(query: str, namespace: str = "ms_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for MS-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ms_agent_get_info() -> dict:
    """Return MS-Agent integration info for discovery/registry."""
    return {
        "name": "MS-Agent",
        "repo": "https://github.com/modelscope/ms-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _MS_AGENT_AVAILABLE,
        "load_error": _MS_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ms_agent_available",
            "ms_agent_memory_add",
            "ms_agent_memory_search",
        ],
    }


__all__ = [
    "is_ms_agent_available",
    "ms_agent_memory_add",
    "ms_agent_memory_search",
    "ms_agent_get_info",
]

if _MS_AGENT_AVAILABLE:
    _logger.info("MS-Agent adapter configured")
else:
    _logger.debug("MS-Agent adapter not configured")
