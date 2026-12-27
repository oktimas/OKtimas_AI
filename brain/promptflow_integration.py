"""Prompt flow integration for OKTIMAS.

Prompt flow (MIT) [B40] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/promptflow

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PROMPTFLOW_AVAILABLE = False
_PROMPTFLOW_IMPORT_ERROR = None
try:
    import promptflow  # type: ignore
    _PROMPTFLOW_AVAILABLE = True
    _PROMPTFLOW_IMPORT_ERROR = None
except Exception as exc:
    _PROMPTFLOW_AVAILABLE = False
    _PROMPTFLOW_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.promptflow")
_ENV_REQUIRED = ()


def is_promptflow_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PROMPTFLOW_AVAILABLE


def promptflow_memory_add(text: str, namespace: str = "promptflow") -> str:
    """Store a note in the OKTIMAS memory layer under the Prompt flow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptflow_memory_search(query: str, namespace: str = "promptflow", k: int = 3) -> list:
    """Search OKTIMAS memory for Prompt flow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptflow_get_info() -> dict:
    """Return Prompt flow integration info for discovery/registry."""
    info = {
        "name": "Prompt flow",
        "repo": "https://github.com/microsoft/promptflow",
        "license": "MIT",
        "package": "promptflow",
        "available": _PROMPTFLOW_AVAILABLE,
        "load_error": _PROMPTFLOW_IMPORT_ERROR,
        "capabilities": [
            "is_promptflow_available",
            "promptflow_memory_add",
            "promptflow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_promptflow_available",
    "promptflow_memory_add",
    "promptflow_memory_search",
    "promptflow_get_info",
]

if _PROMPTFLOW_AVAILABLE:
    _logger.info("Prompt flow integration loaded")
else:
    _logger.debug("Prompt flow not available - no-op bridge")
