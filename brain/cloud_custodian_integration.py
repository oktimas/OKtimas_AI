"""cloud-custodian integration for OKTIMAS.

cloud-custodian (Apache Software License) [1593] — optional Python package bridge with OKTIMAS memory.
https://github.com/cloud-custodian/cloud-custodian

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CLOUD_CUSTODIAN_AVAILABLE = False
_CLOUD_CUSTODIAN_IMPORT_ERROR = None
try:
    import c7n  # type: ignore
    _CLOUD_CUSTODIAN_AVAILABLE = True
    _CLOUD_CUSTODIAN_IMPORT_ERROR = None
except BaseException as exc:
    _CLOUD_CUSTODIAN_AVAILABLE = False
    _CLOUD_CUSTODIAN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cloud_custodian")
_ENV_REQUIRED = ()


def is_cloud_custodian_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CLOUD_CUSTODIAN_AVAILABLE


def cloud_custodian_memory_add(text: str, namespace: str = "cloud_custodian") -> str:
    """Store a note in the OKTIMAS memory layer under the cloud-custodian namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloud_custodian_memory_search(query: str, namespace: str = "cloud_custodian", k: int = 3) -> list:
    """Search OKTIMAS memory for cloud-custodian notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloud_custodian_get_info() -> dict:
    """Return cloud-custodian integration info for discovery/registry."""
    info = {
        "name": "cloud-custodian",
        "repo": "https://github.com/cloud-custodian/cloud-custodian",
        "license": "Apache Software License",
        "package": "c7n",
        "available": _CLOUD_CUSTODIAN_AVAILABLE,
        "load_error": _CLOUD_CUSTODIAN_IMPORT_ERROR,
        "capabilities": [
            "is_cloud_custodian_available",
            "cloud_custodian_memory_add",
            "cloud_custodian_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cloud_custodian_available",
    "cloud_custodian_memory_add",
    "cloud_custodian_memory_search",
    "cloud_custodian_get_info",
]

if _CLOUD_CUSTODIAN_AVAILABLE:
    _logger.info("cloud-custodian integration loaded")
else:
    _logger.debug("cloud-custodian not available - no-op bridge")
