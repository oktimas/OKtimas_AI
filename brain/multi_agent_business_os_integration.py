"""multi-agent-business-os integration for OKTIMAS.

multi-agent-business-os (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hamza01055/multi-agent-business-os

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MULTI_AGENT_BUSINESS_OS_URL',)
_MULTI_AGENT_BUSINESS_OS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MULTI_AGENT_BUSINESS_OS_ENDPOINT = _val
        break
_MULTI_AGENT_BUSINESS_OS_AVAILABLE = bool(_MULTI_AGENT_BUSINESS_OS_ENDPOINT)
_MULTI_AGENT_BUSINESS_OS_IMPORT_ERROR = None if _MULTI_AGENT_BUSINESS_OS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the multi-agent-business-os adapter"
)


_logger = logging.getLogger("oktimas.multi_agent_business_os")


def is_multi_agent_business_os_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MULTI_AGENT_BUSINESS_OS_AVAILABLE


def multi_agent_business_os_memory_add(text: str, namespace: str = "multi_agent_business_os") -> str:
    """Store a note in the OKTIMAS memory layer under the multi-agent-business-os namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def multi_agent_business_os_memory_search(query: str, namespace: str = "multi_agent_business_os", k: int = 3) -> list:
    """Search OKTIMAS memory for multi-agent-business-os notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def multi_agent_business_os_get_info() -> dict:
    """Return multi-agent-business-os integration info for discovery/registry."""
    return {
        "name": "multi-agent-business-os",
        "repo": "https://github.com/hamza01055/multi-agent-business-os",
        "license": "unverified",
        "kind": "adapter",
        "available": _MULTI_AGENT_BUSINESS_OS_AVAILABLE,
        "load_error": _MULTI_AGENT_BUSINESS_OS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_multi_agent_business_os_available",
            "multi_agent_business_os_memory_add",
            "multi_agent_business_os_memory_search",
        ],
    }


__all__ = [
    "is_multi_agent_business_os_available",
    "multi_agent_business_os_memory_add",
    "multi_agent_business_os_memory_search",
    "multi_agent_business_os_get_info",
]

if _MULTI_AGENT_BUSINESS_OS_AVAILABLE:
    _logger.info("multi-agent-business-os adapter configured")
else:
    _logger.debug("multi-agent-business-os adapter not configured")
