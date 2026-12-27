"""Poetry integration for OKTIMAS.

Poetry (unverified) [482] — optional Python package bridge with OKTIMAS memory.
https://github.com/python-poetry/poetry

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_POETRY_AVAILABLE = False
_POETRY_IMPORT_ERROR = None
try:
    import poetry  # type: ignore
    _POETRY_AVAILABLE = True
    _POETRY_IMPORT_ERROR = None
except BaseException as exc:
    _POETRY_AVAILABLE = False
    _POETRY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.poetry")
_ENV_REQUIRED = ()


def is_poetry_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _POETRY_AVAILABLE


def poetry_memory_add(text: str, namespace: str = "poetry") -> str:
    """Store a note in the OKTIMAS memory layer under the Poetry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def poetry_memory_search(query: str, namespace: str = "poetry", k: int = 3) -> list:
    """Search OKTIMAS memory for Poetry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def poetry_get_info() -> dict:
    """Return Poetry integration info for discovery/registry."""
    info = {
        "name": "Poetry",
        "repo": "https://github.com/python-poetry/poetry",
        "license": "unverified",
        "package": "poetry",
        "available": _POETRY_AVAILABLE,
        "load_error": _POETRY_IMPORT_ERROR,
        "capabilities": [
            "is_poetry_available",
            "poetry_memory_add",
            "poetry_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_poetry_available",
    "poetry_memory_add",
    "poetry_memory_search",
    "poetry_get_info",
]

if _POETRY_AVAILABLE:
    _logger.info("Poetry integration loaded")
else:
    _logger.debug("Poetry not available - no-op bridge")
