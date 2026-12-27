"""Stripe Agent Toolkit integration for OKTIMAS.

Stripe Agent Toolkit (MIT) [B137] — optional Python package bridge with OKTIMAS memory.
https://github.com/stripe/agent-toolkit

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STRIPE_AGENT_TOOLKIT_AVAILABLE = False
_STRIPE_AGENT_TOOLKIT_IMPORT_ERROR = None
try:
    import stripe_agent_toolkit  # type: ignore
    _STRIPE_AGENT_TOOLKIT_AVAILABLE = True
    _STRIPE_AGENT_TOOLKIT_IMPORT_ERROR = None
except Exception as exc:
    _STRIPE_AGENT_TOOLKIT_AVAILABLE = False
    _STRIPE_AGENT_TOOLKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.stripe_agent_toolkit")
_ENV_REQUIRED = ('STRIPE_SECRET_KEY',)


def is_stripe_agent_toolkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STRIPE_AGENT_TOOLKIT_AVAILABLE


def stripe_agent_toolkit_memory_add(text: str, namespace: str = "stripe_agent_toolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the Stripe Agent Toolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stripe_agent_toolkit_memory_search(query: str, namespace: str = "stripe_agent_toolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for Stripe Agent Toolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stripe_agent_toolkit_get_info() -> dict:
    """Return Stripe Agent Toolkit integration info for discovery/registry."""
    info = {
        "name": "Stripe Agent Toolkit",
        "repo": "https://github.com/stripe/agent-toolkit",
        "license": "MIT",
        "package": "stripe-agent-toolkit",
        "available": _STRIPE_AGENT_TOOLKIT_AVAILABLE,
        "load_error": _STRIPE_AGENT_TOOLKIT_IMPORT_ERROR,
        "capabilities": [
            "is_stripe_agent_toolkit_available",
            "stripe_agent_toolkit_memory_add",
            "stripe_agent_toolkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_stripe_agent_toolkit_available",
    "stripe_agent_toolkit_memory_add",
    "stripe_agent_toolkit_memory_search",
    "stripe_agent_toolkit_get_info",
]

if _STRIPE_AGENT_TOOLKIT_AVAILABLE:
    _logger.info("Stripe Agent Toolkit integration loaded")
else:
    _logger.debug("Stripe Agent Toolkit not available - no-op bridge")
