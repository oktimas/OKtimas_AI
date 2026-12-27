"""opendatacube/datacube-core integration for OKTIMAS.

opendatacube/datacube-core (unverified) [1293] — optional Python package bridge with OKTIMAS memory.
https://github.com/opendatacube/datacube-core

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DATACUBE_CORE_AVAILABLE = False
_DATACUBE_CORE_IMPORT_ERROR = None
try:
    import datacube  # type: ignore
    _DATACUBE_CORE_AVAILABLE = True
    _DATACUBE_CORE_IMPORT_ERROR = None
except BaseException as exc:
    _DATACUBE_CORE_AVAILABLE = False
    _DATACUBE_CORE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.datacube_core")
_ENV_REQUIRED = ()


def is_datacube_core_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DATACUBE_CORE_AVAILABLE


def datacube_core_memory_add(text: str, namespace: str = "datacube_core") -> str:
    """Store a note in the OKTIMAS memory layer under the opendatacube/datacube-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datacube_core_memory_search(query: str, namespace: str = "datacube_core", k: int = 3) -> list:
    """Search OKTIMAS memory for opendatacube/datacube-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datacube_core_get_info() -> dict:
    """Return opendatacube/datacube-core integration info for discovery/registry."""
    info = {
        "name": "opendatacube/datacube-core",
        "repo": "https://github.com/opendatacube/datacube-core",
        "license": "unverified",
        "package": "datacube",
        "available": _DATACUBE_CORE_AVAILABLE,
        "load_error": _DATACUBE_CORE_IMPORT_ERROR,
        "capabilities": [
            "is_datacube_core_available",
            "datacube_core_memory_add",
            "datacube_core_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_datacube_core_available",
    "datacube_core_memory_add",
    "datacube_core_memory_search",
    "datacube_core_get_info",
]

if _DATACUBE_CORE_AVAILABLE:
    _logger.info("opendatacube/datacube-core integration loaded")
else:
    _logger.debug("opendatacube/datacube-core not available - no-op bridge")
