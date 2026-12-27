"""LAMMPS integration for OKTIMAS.

LAMMPS (GNU General Public License v2 (GPLv2)) [978] — optional Python package bridge with OKTIMAS memory.
https://github.com/lammps/lammps

License: GNU General Public License v2 (GPLv2). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAMMPS_AVAILABLE = False
_LAMMPS_IMPORT_ERROR = None
try:
    import lammps  # type: ignore
    _LAMMPS_AVAILABLE = True
    _LAMMPS_IMPORT_ERROR = None
except BaseException as exc:
    _LAMMPS_AVAILABLE = False
    _LAMMPS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lammps")
_ENV_REQUIRED = ()


def is_lammps_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAMMPS_AVAILABLE


def lammps_memory_add(text: str, namespace: str = "lammps") -> str:
    """Store a note in the OKTIMAS memory layer under the LAMMPS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lammps_memory_search(query: str, namespace: str = "lammps", k: int = 3) -> list:
    """Search OKTIMAS memory for LAMMPS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lammps_get_info() -> dict:
    """Return LAMMPS integration info for discovery/registry."""
    info = {
        "name": "LAMMPS",
        "repo": "https://github.com/lammps/lammps",
        "license": "GNU General Public License v2 (GPLv2)",
        "package": "lammps",
        "available": _LAMMPS_AVAILABLE,
        "load_error": _LAMMPS_IMPORT_ERROR,
        "capabilities": [
            "is_lammps_available",
            "lammps_memory_add",
            "lammps_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lammps_available",
    "lammps_memory_add",
    "lammps_memory_search",
    "lammps_get_info",
]

if _LAMMPS_AVAILABLE:
    _logger.info("LAMMPS integration loaded")
else:
    _logger.debug("LAMMPS not available - no-op bridge")
