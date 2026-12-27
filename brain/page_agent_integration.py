"""page-agent integration for OKTIMAS.

page-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/page-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAGE_AGENT_URL',)
_PAGE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAGE_AGENT_ENDPOINT = _val
        break
_PAGE_AGENT_AVAILABLE = bool(_PAGE_AGENT_ENDPOINT)
_PAGE_AGENT_IMPORT_ERROR = None if _PAGE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the page-agent adapter"
)


_logger = logging.getLogger("oktimas.page_agent")


def is_page_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAGE_AGENT_AVAILABLE


def page_agent_memory_add(text: str, namespace: str = "page_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the page-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def page_agent_memory_search(query: str, namespace: str = "page_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for page-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def page_agent_get_info() -> dict:
    """Return page-agent integration info for discovery/registry."""
    return {
        "name": "page-agent",
        "repo": "https://github.com/alibaba/page-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAGE_AGENT_AVAILABLE,
        "load_error": _PAGE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_page_agent_available",
            "page_agent_memory_add",
            "page_agent_memory_search",
        ],
    }


__all__ = [
    "is_page_agent_available",
    "page_agent_memory_add",
    "page_agent_memory_search",
    "page_agent_get_info",
]

if _PAGE_AGENT_AVAILABLE:
    _logger.info("page-agent adapter configured")
else:
    _logger.debug("page-agent adapter not configured")
