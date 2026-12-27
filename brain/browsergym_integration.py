"""BrowserGym integration for OKTIMAS.

BrowserGym (Apache-2.0) [B207] — optional Python package bridge with OKTIMAS memory.
https://github.com/ServiceNow/BrowserGym

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BROWSERGYM_AVAILABLE = False
_BROWSERGYM_IMPORT_ERROR = None
try:
    import browsergym  # type: ignore
    _BROWSERGYM_AVAILABLE = True
    _BROWSERGYM_IMPORT_ERROR = None
except Exception as exc:
    _BROWSERGYM_AVAILABLE = False
    _BROWSERGYM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.browsergym")
_ENV_REQUIRED = ()


def is_browsergym_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BROWSERGYM_AVAILABLE


def browsergym_memory_add(text: str, namespace: str = "browsergym") -> str:
    """Store a note in the OKTIMAS memory layer under the BrowserGym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browsergym_memory_search(query: str, namespace: str = "browsergym", k: int = 3) -> list:
    """Search OKTIMAS memory for BrowserGym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browsergym_get_info() -> dict:
    """Return BrowserGym integration info for discovery/registry."""
    info = {
        "name": "BrowserGym",
        "repo": "https://github.com/ServiceNow/BrowserGym",
        "license": "Apache-2.0",
        "package": "browsergym",
        "available": _BROWSERGYM_AVAILABLE,
        "load_error": _BROWSERGYM_IMPORT_ERROR,
        "capabilities": [
            "is_browsergym_available",
            "browsergym_memory_add",
            "browsergym_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_browsergym_available",
    "browsergym_memory_add",
    "browsergym_memory_search",
    "browsergym_get_info",
]

if _BROWSERGYM_AVAILABLE:
    _logger.info("BrowserGym integration loaded")
else:
    _logger.debug("BrowserGym not available - no-op bridge")
