"""agentic-security integration for OKTIMAS.

agentic-security (unverified) [1488] — optional Python package bridge with OKTIMAS memory.
https://github.com/msoedov/agentic_security

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTIC_SECURITY_AVAILABLE = False
_AGENTIC_SECURITY_IMPORT_ERROR = None
try:
    import agentic_security  # type: ignore
    _AGENTIC_SECURITY_AVAILABLE = True
    _AGENTIC_SECURITY_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTIC_SECURITY_AVAILABLE = False
    _AGENTIC_SECURITY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentic_security")
_ENV_REQUIRED = ()


def is_agentic_security_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTIC_SECURITY_AVAILABLE


def agentic_security_memory_add(text: str, namespace: str = "agentic_security") -> str:
    """Store a note in the OKTIMAS memory layer under the agentic-security namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_security_memory_search(query: str, namespace: str = "agentic_security", k: int = 3) -> list:
    """Search OKTIMAS memory for agentic-security notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_security_get_info() -> dict:
    """Return agentic-security integration info for discovery/registry."""
    info = {
        "name": "agentic-security",
        "repo": "https://github.com/msoedov/agentic_security",
        "license": "unverified",
        "package": "agentic_security",
        "available": _AGENTIC_SECURITY_AVAILABLE,
        "load_error": _AGENTIC_SECURITY_IMPORT_ERROR,
        "capabilities": [
            "is_agentic_security_available",
            "agentic_security_memory_add",
            "agentic_security_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentic_security_available",
    "agentic_security_memory_add",
    "agentic_security_memory_search",
    "agentic_security_get_info",
]

if _AGENTIC_SECURITY_AVAILABLE:
    _logger.info("agentic-security integration loaded")
else:
    _logger.debug("agentic-security not available - no-op bridge")
