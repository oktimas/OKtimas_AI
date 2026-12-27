"""Polars integration for OKTIMAS.

Fast columnar dataframe engine.
https://github.com/pola-rs/polars

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_POLARS_AVAILABLE = False
_POLARS_IMPORT_ERROR = None
try:
    import polars  # type: ignore
    _POLARS_AVAILABLE = True
    _POLARS_IMPORT_ERROR = None
except Exception as exc:
    _POLARS_AVAILABLE = False
    _POLARS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.polars")
_ENV_REQUIRED = ()


def is_polars_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _POLARS_AVAILABLE


def polars_memory_add(text: str, namespace: str = "polars") -> str:
    """Store a note in the OKTIMAS memory layer under the Polars namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polars_memory_search(query: str, namespace: str = "polars", k: int = 3) -> list:
    """Search OKTIMAS memory for Polars notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polars_get_info() -> dict:
    """Return Polars integration info for discovery/registry."""
    info = {
        "name": "Polars",
        "repo": "https://github.com/pola-rs/polars",
        "license": "MIT",
        "package": "polars",
        "available": _POLARS_AVAILABLE,
        "load_error": _POLARS_IMPORT_ERROR,
        "capabilities": [
            "is_polars_available",
            "polars_memory_add",
            "polars_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_polars_available",
    "polars_memory_add",
    "polars_memory_search",
    "polars_get_info",
]

if _POLARS_AVAILABLE:
    _logger.info("Polars integration loaded")
else:
    _logger.debug("Polars not available - no-op bridge")
