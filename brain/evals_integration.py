"""OpenAI Evals integration for OKTIMAS.

OpenAI Evals (unverified) [1172] — optional Python package bridge with OKTIMAS memory.
https://github.com/openai/evals

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EVALS_AVAILABLE = False
_EVALS_IMPORT_ERROR = None
try:
    import evals  # type: ignore
    _EVALS_AVAILABLE = True
    _EVALS_IMPORT_ERROR = None
except BaseException as exc:
    _EVALS_AVAILABLE = False
    _EVALS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.evals")
_ENV_REQUIRED = ()


def is_evals_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EVALS_AVAILABLE


def evals_memory_add(text: str, namespace: str = "evals") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAI Evals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evals_memory_search(query: str, namespace: str = "evals", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAI Evals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evals_get_info() -> dict:
    """Return OpenAI Evals integration info for discovery/registry."""
    info = {
        "name": "OpenAI Evals",
        "repo": "https://github.com/openai/evals",
        "license": "unverified",
        "package": "evals",
        "available": _EVALS_AVAILABLE,
        "load_error": _EVALS_IMPORT_ERROR,
        "capabilities": [
            "is_evals_available",
            "evals_memory_add",
            "evals_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_evals_available",
    "evals_memory_add",
    "evals_memory_search",
    "evals_get_info",
]

if _EVALS_AVAILABLE:
    _logger.info("OpenAI Evals integration loaded")
else:
    _logger.debug("OpenAI Evals not available - no-op bridge")
