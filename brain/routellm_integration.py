"""RouteLLM integration for OKTIMAS.

RouteLLM (unverified) [240] — optional Python package bridge with OKTIMAS memory.
https://github.com/lm-sys/RouteLLM

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ROUTELLM_AVAILABLE = False
_ROUTELLM_IMPORT_ERROR = None
try:
    import routellm  # type: ignore
    _ROUTELLM_AVAILABLE = True
    _ROUTELLM_IMPORT_ERROR = None
except BaseException as exc:
    _ROUTELLM_AVAILABLE = False
    _ROUTELLM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.routellm")
_ENV_REQUIRED = ('ROUTELLM_URL',)


def is_routellm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ROUTELLM_AVAILABLE


def routellm_memory_add(text: str, namespace: str = "routellm") -> str:
    """Store a note in the OKTIMAS memory layer under the RouteLLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def routellm_memory_search(query: str, namespace: str = "routellm", k: int = 3) -> list:
    """Search OKTIMAS memory for RouteLLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def routellm_get_info() -> dict:
    """Return RouteLLM integration info for discovery/registry."""
    info = {
        "name": "RouteLLM",
        "repo": "https://github.com/lm-sys/RouteLLM",
        "license": "unverified",
        "package": "routellm",
        "available": _ROUTELLM_AVAILABLE,
        "load_error": _ROUTELLM_IMPORT_ERROR,
        "capabilities": [
            "is_routellm_available",
            "routellm_memory_add",
            "routellm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_routellm_available",
    "routellm_memory_add",
    "routellm_memory_search",
    "routellm_get_info",
]

if _ROUTELLM_AVAILABLE:
    _logger.info("RouteLLM integration loaded")
else:
    _logger.debug("RouteLLM not available - no-op bridge")
