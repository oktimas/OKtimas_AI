"""LitGPT integration for OKTIMAS.

LitGPT (Apache-2.0) [B176] — optional Python package bridge with OKTIMAS memory.
https://github.com/Lightning-AI/litgpt

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LITGPT_AVAILABLE = False
_LITGPT_IMPORT_ERROR = None
try:
    import litgpt  # type: ignore
    _LITGPT_AVAILABLE = True
    _LITGPT_IMPORT_ERROR = None
except Exception as exc:
    _LITGPT_AVAILABLE = False
    _LITGPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.litgpt")
_ENV_REQUIRED = ()


def is_litgpt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LITGPT_AVAILABLE


def litgpt_memory_add(text: str, namespace: str = "litgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the LitGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def litgpt_memory_search(query: str, namespace: str = "litgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for LitGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def litgpt_get_info() -> dict:
    """Return LitGPT integration info for discovery/registry."""
    info = {
        "name": "LitGPT",
        "repo": "https://github.com/Lightning-AI/litgpt",
        "license": "Apache-2.0",
        "package": "litgpt",
        "available": _LITGPT_AVAILABLE,
        "load_error": _LITGPT_IMPORT_ERROR,
        "capabilities": [
            "is_litgpt_available",
            "litgpt_memory_add",
            "litgpt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_litgpt_available",
    "litgpt_memory_add",
    "litgpt_memory_search",
    "litgpt_get_info",
]

if _LITGPT_AVAILABLE:
    _logger.info("LitGPT integration loaded")
else:
    _logger.debug("LitGPT not available - no-op bridge")
