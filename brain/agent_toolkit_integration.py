"""stripe-agent-toolkit integration for OKTIMAS.

stripe-agent-toolkit (unverified) [1557] — optional Python package bridge with OKTIMAS memory.
https://github.com/stripe/ai

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENT_TOOLKIT_AVAILABLE = False
_AGENT_TOOLKIT_IMPORT_ERROR = None
try:
    import stripe_agent_toolkit  # type: ignore
    _AGENT_TOOLKIT_AVAILABLE = True
    _AGENT_TOOLKIT_IMPORT_ERROR = None
except BaseException as exc:
    _AGENT_TOOLKIT_AVAILABLE = False
    _AGENT_TOOLKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agent_toolkit")
_ENV_REQUIRED = ()


def is_agent_toolkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENT_TOOLKIT_AVAILABLE


def agent_toolkit_memory_add(text: str, namespace: str = "agent_toolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the stripe-agent-toolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_toolkit_memory_search(query: str, namespace: str = "agent_toolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for stripe-agent-toolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_toolkit_get_info() -> dict:
    """Return stripe-agent-toolkit integration info for discovery/registry."""
    info = {
        "name": "stripe-agent-toolkit",
        "repo": "https://github.com/stripe/ai",
        "license": "unverified",
        "package": "stripe-agent-toolkit",
        "available": _AGENT_TOOLKIT_AVAILABLE,
        "load_error": _AGENT_TOOLKIT_IMPORT_ERROR,
        "capabilities": [
            "is_agent_toolkit_available",
            "agent_toolkit_memory_add",
            "agent_toolkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agent_toolkit_available",
    "agent_toolkit_memory_add",
    "agent_toolkit_memory_search",
    "agent_toolkit_get_info",
]

if _AGENT_TOOLKIT_AVAILABLE:
    _logger.info("stripe-agent-toolkit integration loaded")
else:
    _logger.debug("stripe-agent-toolkit not available - no-op bridge")
