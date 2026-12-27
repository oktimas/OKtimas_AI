"""netCDF4 integration for OKTIMAS.

netCDF4 (unverified) [847] — optional Python package bridge with OKTIMAS memory.
https://github.com/Unidata/netcdf4-python

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NETCDF4_PYTHON_AVAILABLE = False
_NETCDF4_PYTHON_IMPORT_ERROR = None
try:
    import netCDF4  # type: ignore
    _NETCDF4_PYTHON_AVAILABLE = True
    _NETCDF4_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _NETCDF4_PYTHON_AVAILABLE = False
    _NETCDF4_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.netcdf4_python")
_ENV_REQUIRED = ()


def is_netcdf4_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NETCDF4_PYTHON_AVAILABLE


def netcdf4_python_memory_add(text: str, namespace: str = "netcdf4_python") -> str:
    """Store a note in the OKTIMAS memory layer under the netCDF4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netcdf4_python_memory_search(query: str, namespace: str = "netcdf4_python", k: int = 3) -> list:
    """Search OKTIMAS memory for netCDF4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netcdf4_python_get_info() -> dict:
    """Return netCDF4 integration info for discovery/registry."""
    info = {
        "name": "netCDF4",
        "repo": "https://github.com/Unidata/netcdf4-python",
        "license": "unverified",
        "package": "netCDF4",
        "available": _NETCDF4_PYTHON_AVAILABLE,
        "load_error": _NETCDF4_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_netcdf4_python_available",
            "netcdf4_python_memory_add",
            "netcdf4_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_netcdf4_python_available",
    "netcdf4_python_memory_add",
    "netcdf4_python_memory_search",
    "netcdf4_python_get_info",
]

if _NETCDF4_PYTHON_AVAILABLE:
    _logger.info("netCDF4 integration loaded")
else:
    _logger.debug("netCDF4 not available - no-op bridge")
