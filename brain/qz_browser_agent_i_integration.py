"""qz-browser-agent integration for OKTIMAS.

qz-browser-agent (Apache-2.0) [38] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/qz-browser-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QZ_BROWSER_AGENT_I_URL',)
_QZ_BROWSER_AGENT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QZ_BROWSER_AGENT_I_ENDPOINT = _val
        break
_QZ_BROWSER_AGENT_I_AVAILABLE = bool(_QZ_BROWSER_AGENT_I_ENDPOINT)
_QZ_BROWSER_AGENT_I_IMPORT_ERROR = None if _QZ_BROWSER_AGENT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qz-browser-agent adapter"
)


_logger = logging.getLogger("oktimas.qz_browser_agent_i")


def is_qz_browser_agent_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QZ_BROWSER_AGENT_I_AVAILABLE


def qz_browser_agent_i_memory_add(text: str, namespace: str = "qz_browser_agent_i") -> str:
    """Store a note in the OKTIMAS memory layer under the qz-browser-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qz_browser_agent_i_memory_search(query: str, namespace: str = "qz_browser_agent_i", k: int = 3) -> list:
    """Search OKTIMAS memory for qz-browser-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qz_browser_agent_i_get_info() -> dict:
    """Return qz-browser-agent integration info for discovery/registry."""
    return {
        "name": "qz-browser-agent",
        "repo": "https://github.com/alibaba/qz-browser-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QZ_BROWSER_AGENT_I_AVAILABLE,
        "load_error": _QZ_BROWSER_AGENT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qz_browser_agent_i_available",
            "qz_browser_agent_i_memory_add",
            "qz_browser_agent_i_memory_search",
        ],
    }


__all__ = [
    "is_qz_browser_agent_i_available",
    "qz_browser_agent_i_memory_add",
    "qz_browser_agent_i_memory_search",
    "qz_browser_agent_i_get_info",
]

if _QZ_BROWSER_AGENT_I_AVAILABLE:
    _logger.info("qz-browser-agent adapter configured")
else:
    _logger.debug("qz-browser-agent adapter not configured")
