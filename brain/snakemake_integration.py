"""Snakemake integration for OKTIMAS.

Workflow management engine.
https://github.com/snakemake/snakemake

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SNAKEMAKE_AVAILABLE = False
_SNAKEMAKE_IMPORT_ERROR = None
try:
    import snakemake  # type: ignore
    _SNAKEMAKE_AVAILABLE = True
    _SNAKEMAKE_IMPORT_ERROR = None
except Exception as exc:
    _SNAKEMAKE_AVAILABLE = False
    _SNAKEMAKE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.snakemake")
_ENV_REQUIRED = ()


def is_snakemake_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SNAKEMAKE_AVAILABLE


def snakemake_memory_add(text: str, namespace: str = "snakemake") -> str:
    """Store a note in the OKTIMAS memory layer under the Snakemake namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snakemake_memory_search(query: str, namespace: str = "snakemake", k: int = 3) -> list:
    """Search OKTIMAS memory for Snakemake notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snakemake_get_info() -> dict:
    """Return Snakemake integration info for discovery/registry."""
    info = {
        "name": "Snakemake",
        "repo": "https://github.com/snakemake/snakemake",
        "license": "MIT",
        "package": "snakemake",
        "available": _SNAKEMAKE_AVAILABLE,
        "load_error": _SNAKEMAKE_IMPORT_ERROR,
        "capabilities": [
            "is_snakemake_available",
            "snakemake_memory_add",
            "snakemake_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_snakemake_available",
    "snakemake_memory_add",
    "snakemake_memory_search",
    "snakemake_get_info",
]

if _SNAKEMAKE_AVAILABLE:
    _logger.info("Snakemake integration loaded")
else:
    _logger.debug("Snakemake not available - no-op bridge")
