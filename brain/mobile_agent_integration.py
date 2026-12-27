"""Mobile-Agent integration for OKTIMAS.

Mobile-Agent (Apache-2.0) [B70] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/X-PLUG/MobileAgent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILE_AGENT_DIR',)
_MOBILE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILE_AGENT_ENDPOINT = _val
        break
_MOBILE_AGENT_AVAILABLE = bool(_MOBILE_AGENT_ENDPOINT)
_MOBILE_AGENT_IMPORT_ERROR = None if _MOBILE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mobile-Agent adapter"
)


_logger = logging.getLogger("oktimas.mobile_agent")


def is_mobile_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILE_AGENT_AVAILABLE


def mobile_agent_memory_add(text: str, namespace: str = "mobile_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Mobile-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobile_agent_memory_search(query: str, namespace: str = "mobile_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Mobile-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobile_agent_get_info() -> dict:
    """Return Mobile-Agent integration info for discovery/registry."""
    return {
        "name": "Mobile-Agent",
        "repo": "https://github.com/X-PLUG/MobileAgent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MOBILE_AGENT_AVAILABLE,
        "load_error": _MOBILE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobile_agent_available",
            "mobile_agent_memory_add",
            "mobile_agent_memory_search",
        ],
    }


__all__ = [
    "is_mobile_agent_available",
    "mobile_agent_memory_add",
    "mobile_agent_memory_search",
    "mobile_agent_get_info",
]

if _MOBILE_AGENT_AVAILABLE:
    _logger.info("Mobile-Agent adapter configured")
else:
    _logger.debug("Mobile-Agent adapter not configured")
