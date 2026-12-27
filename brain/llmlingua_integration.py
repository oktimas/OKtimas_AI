"""microsoft/LLMLingua integration for OKTIMAS.

microsoft/LLMLingua (MIT) [1668] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/LLMLingua

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLMLINGUA_AVAILABLE = False
_LLMLINGUA_IMPORT_ERROR = None
try:
    import llmlingua  # type: ignore
    _LLMLINGUA_AVAILABLE = True
    _LLMLINGUA_IMPORT_ERROR = None
except Exception as exc:
    _LLMLINGUA_AVAILABLE = False
    _LLMLINGUA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llmlingua")
_ENV_REQUIRED = ()


def is_llmlingua_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLMLINGUA_AVAILABLE


def llmlingua_memory_add(text: str, namespace: str = "llmlingua") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/LLMLingua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmlingua_memory_search(query: str, namespace: str = "llmlingua", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/LLMLingua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmlingua_get_info() -> dict:
    """Return microsoft/LLMLingua integration info for discovery/registry."""
    info = {
        "name": "microsoft/LLMLingua",
        "repo": "https://github.com/microsoft/LLMLingua",
        "license": "MIT",
        "package": "llmlingua",
        "available": _LLMLINGUA_AVAILABLE,
        "load_error": _LLMLINGUA_IMPORT_ERROR,
        "capabilities": [
            "is_llmlingua_available",
            "llmlingua_memory_add",
            "llmlingua_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llmlingua_available",
    "llmlingua_memory_add",
    "llmlingua_memory_search",
    "llmlingua_get_info",
]

if _LLMLINGUA_AVAILABLE:
    _logger.info("microsoft/LLMLingua integration loaded")
else:
    _logger.debug("microsoft/LLMLingua not available - no-op bridge")
