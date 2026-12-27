"""Inspect Evals integration for OKTIMAS.

Inspect Evals (MIT) [B213] — optional Python package bridge with OKTIMAS memory.
https://github.com/UKGovernmentBEIS/inspect_evals

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INSPECT_EVALS_AVAILABLE = False
_INSPECT_EVALS_IMPORT_ERROR = None
try:
    import inspect_evals  # type: ignore
    _INSPECT_EVALS_AVAILABLE = True
    _INSPECT_EVALS_IMPORT_ERROR = None
except Exception as exc:
    _INSPECT_EVALS_AVAILABLE = False
    _INSPECT_EVALS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.inspect_evals")
_ENV_REQUIRED = ()


def is_inspect_evals_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INSPECT_EVALS_AVAILABLE


def inspect_evals_memory_add(text: str, namespace: str = "inspect_evals") -> str:
    """Store a note in the OKTIMAS memory layer under the Inspect Evals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inspect_evals_memory_search(query: str, namespace: str = "inspect_evals", k: int = 3) -> list:
    """Search OKTIMAS memory for Inspect Evals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inspect_evals_get_info() -> dict:
    """Return Inspect Evals integration info for discovery/registry."""
    info = {
        "name": "Inspect Evals",
        "repo": "https://github.com/UKGovernmentBEIS/inspect_evals",
        "license": "MIT",
        "package": "inspect-evals",
        "available": _INSPECT_EVALS_AVAILABLE,
        "load_error": _INSPECT_EVALS_IMPORT_ERROR,
        "capabilities": [
            "is_inspect_evals_available",
            "inspect_evals_memory_add",
            "inspect_evals_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_inspect_evals_available",
    "inspect_evals_memory_add",
    "inspect_evals_memory_search",
    "inspect_evals_get_info",
]

if _INSPECT_EVALS_AVAILABLE:
    _logger.info("Inspect Evals integration loaded")
else:
    _logger.debug("Inspect Evals not available - no-op bridge")
