"""marimo integration for OKTIMAS.

marimo (Apache-2.0) [B315] — optional Python package bridge with OKTIMAS memory.
https://github.com/marimo-team/marimo

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MARIMO_AVAILABLE = False
_MARIMO_IMPORT_ERROR = None
try:
    import marimo  # type: ignore
    _MARIMO_AVAILABLE = True
    _MARIMO_IMPORT_ERROR = None
except Exception as exc:
    _MARIMO_AVAILABLE = False
    _MARIMO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.marimo")
_ENV_REQUIRED = ()


def is_marimo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MARIMO_AVAILABLE


def marimo_memory_add(text: str, namespace: str = "marimo") -> str:
    """Store a note in the OKTIMAS memory layer under the marimo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marimo_memory_search(query: str, namespace: str = "marimo", k: int = 3) -> list:
    """Search OKTIMAS memory for marimo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marimo_get_info() -> dict:
    """Return marimo integration info for discovery/registry."""
    info = {
        "name": "marimo",
        "repo": "https://github.com/marimo-team/marimo",
        "license": "Apache-2.0",
        "package": "marimo",
        "available": _MARIMO_AVAILABLE,
        "load_error": _MARIMO_IMPORT_ERROR,
        "capabilities": [
            "is_marimo_available",
            "marimo_memory_add",
            "marimo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_marimo_available",
    "marimo_memory_add",
    "marimo_memory_search",
    "marimo_get_info",
]

if _MARIMO_AVAILABLE:
    _logger.info("marimo integration loaded")
else:
    _logger.debug("marimo not available - no-op bridge")
