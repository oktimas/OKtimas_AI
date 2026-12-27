"""huggingface/diffusers integration for OKTIMAS.

huggingface/diffusers (Apache-2.0) [1647] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/diffusers

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DIFFUSERS_AVAILABLE = False
_DIFFUSERS_IMPORT_ERROR = None
try:
    import diffusers  # type: ignore
    _DIFFUSERS_AVAILABLE = True
    _DIFFUSERS_IMPORT_ERROR = None
except Exception as exc:
    _DIFFUSERS_AVAILABLE = False
    _DIFFUSERS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.diffusers")
_ENV_REQUIRED = ()


def is_diffusers_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DIFFUSERS_AVAILABLE


def diffusers_memory_add(text: str, namespace: str = "diffusers") -> str:
    """Store a note in the OKTIMAS memory layer under the huggingface/diffusers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diffusers_memory_search(query: str, namespace: str = "diffusers", k: int = 3) -> list:
    """Search OKTIMAS memory for huggingface/diffusers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def diffusers_get_info() -> dict:
    """Return huggingface/diffusers integration info for discovery/registry."""
    info = {
        "name": "huggingface/diffusers",
        "repo": "https://github.com/huggingface/diffusers",
        "license": "Apache-2.0",
        "package": "diffusers",
        "available": _DIFFUSERS_AVAILABLE,
        "load_error": _DIFFUSERS_IMPORT_ERROR,
        "capabilities": [
            "is_diffusers_available",
            "diffusers_memory_add",
            "diffusers_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_diffusers_available",
    "diffusers_memory_add",
    "diffusers_memory_search",
    "diffusers_get_info",
]

if _DIFFUSERS_AVAILABLE:
    _logger.info("huggingface/diffusers integration loaded")
else:
    _logger.debug("huggingface/diffusers not available - no-op bridge")
