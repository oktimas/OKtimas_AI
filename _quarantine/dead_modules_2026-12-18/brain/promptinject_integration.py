"""PromptInject integration for OKTIMAS.

PromptInject (MIT) [55] — optional Python package bridge with OKTIMAS memory.
https://github.com/agencyenterprise/PromptInject

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PROMPTINJECT_AVAILABLE = False
_PROMPTINJECT_IMPORT_ERROR = None
try:
    import promptinject  # type: ignore
    _PROMPTINJECT_AVAILABLE = True
    _PROMPTINJECT_IMPORT_ERROR = None
except BaseException as exc:
    _PROMPTINJECT_AVAILABLE = False
    _PROMPTINJECT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.promptinject")
_ENV_REQUIRED = ('PROMPTINJECT_URL',)


def is_promptinject_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PROMPTINJECT_AVAILABLE


def promptinject_memory_add(text: str, namespace: str = "promptinject") -> str:
    """Store a note in the OKTIMAS memory layer under the PromptInject namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptinject_memory_search(query: str, namespace: str = "promptinject", k: int = 3) -> list:
    """Search OKTIMAS memory for PromptInject notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptinject_get_info() -> dict:
    """Return PromptInject integration info for discovery/registry."""
    info = {
        "name": "PromptInject",
        "repo": "https://github.com/agencyenterprise/PromptInject",
        "license": "MIT",
        "package": "promptinject",
        "available": _PROMPTINJECT_AVAILABLE,
        "load_error": _PROMPTINJECT_IMPORT_ERROR,
        "capabilities": [
            "is_promptinject_available",
            "promptinject_memory_add",
            "promptinject_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_promptinject_available",
    "promptinject_memory_add",
    "promptinject_memory_search",
    "promptinject_get_info",
]

if _PROMPTINJECT_AVAILABLE:
    _logger.info("PromptInject integration loaded")
else:
    _logger.debug("PromptInject not available - no-op bridge")
