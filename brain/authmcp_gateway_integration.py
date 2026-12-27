"""loglux/authmcp-gateway integration for OKTIMAS.

loglux/authmcp-gateway (unverified) [1137] — optional Python package bridge with OKTIMAS memory.
https://github.com/loglux/authmcp-gateway

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AUTHMCP_GATEWAY_AVAILABLE = False
_AUTHMCP_GATEWAY_IMPORT_ERROR = None
try:
    import authmcp_gateway  # type: ignore
    _AUTHMCP_GATEWAY_AVAILABLE = True
    _AUTHMCP_GATEWAY_IMPORT_ERROR = None
except BaseException as exc:
    _AUTHMCP_GATEWAY_AVAILABLE = False
    _AUTHMCP_GATEWAY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.authmcp_gateway")
_ENV_REQUIRED = ()


def is_authmcp_gateway_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AUTHMCP_GATEWAY_AVAILABLE


def authmcp_gateway_memory_add(text: str, namespace: str = "authmcp_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the loglux/authmcp-gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def authmcp_gateway_memory_search(query: str, namespace: str = "authmcp_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for loglux/authmcp-gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def authmcp_gateway_get_info() -> dict:
    """Return loglux/authmcp-gateway integration info for discovery/registry."""
    info = {
        "name": "loglux/authmcp-gateway",
        "repo": "https://github.com/loglux/authmcp-gateway",
        "license": "unverified",
        "package": "authmcp-gateway",
        "available": _AUTHMCP_GATEWAY_AVAILABLE,
        "load_error": _AUTHMCP_GATEWAY_IMPORT_ERROR,
        "capabilities": [
            "is_authmcp_gateway_available",
            "authmcp_gateway_memory_add",
            "authmcp_gateway_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_authmcp_gateway_available",
    "authmcp_gateway_memory_add",
    "authmcp_gateway_memory_search",
    "authmcp_gateway_get_info",
]

if _AUTHMCP_GATEWAY_AVAILABLE:
    _logger.info("loglux/authmcp-gateway integration loaded")
else:
    _logger.debug("loglux/authmcp-gateway not available - no-op bridge")
