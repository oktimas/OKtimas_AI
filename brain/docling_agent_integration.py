"""docling-project/docling-agent integration for OKTIMAS.

docling-project/docling-agent (unverified) [1116] — optional Python package bridge with OKTIMAS memory.
https://github.com/docling-project/docling-agent

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DOCLING_AGENT_AVAILABLE = False
_DOCLING_AGENT_IMPORT_ERROR = None
try:
    import docling_agent  # type: ignore
    _DOCLING_AGENT_AVAILABLE = True
    _DOCLING_AGENT_IMPORT_ERROR = None
except BaseException as exc:
    _DOCLING_AGENT_AVAILABLE = False
    _DOCLING_AGENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.docling_agent")
_ENV_REQUIRED = ()


def is_docling_agent_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DOCLING_AGENT_AVAILABLE


def docling_agent_memory_add(text: str, namespace: str = "docling_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the docling-project/docling-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docling_agent_memory_search(query: str, namespace: str = "docling_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for docling-project/docling-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docling_agent_get_info() -> dict:
    """Return docling-project/docling-agent integration info for discovery/registry."""
    info = {
        "name": "docling-project/docling-agent",
        "repo": "https://github.com/docling-project/docling-agent",
        "license": "unverified",
        "package": "docling-agent",
        "available": _DOCLING_AGENT_AVAILABLE,
        "load_error": _DOCLING_AGENT_IMPORT_ERROR,
        "capabilities": [
            "is_docling_agent_available",
            "docling_agent_memory_add",
            "docling_agent_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_docling_agent_available",
    "docling_agent_memory_add",
    "docling_agent_memory_search",
    "docling_agent_get_info",
]

if _DOCLING_AGENT_AVAILABLE:
    _logger.info("docling-project/docling-agent integration loaded")
else:
    _logger.debug("docling-project/docling-agent not available - no-op bridge")
