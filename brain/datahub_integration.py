"""DataHub integration for OKTIMAS.

Metadata platform client and emitter.
https://github.com/datahub-project/datahub

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DATAHUB_AVAILABLE = False
_DATAHUB_IMPORT_ERROR = None
try:
    import datahub  # type: ignore
    _DATAHUB_AVAILABLE = True
    _DATAHUB_IMPORT_ERROR = None
except Exception as exc:
    _DATAHUB_AVAILABLE = False
    _DATAHUB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.datahub")
_ENV_REQUIRED = ()


def is_datahub_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DATAHUB_AVAILABLE


def datahub_memory_add(text: str, namespace: str = "datahub") -> str:
    """Store a note in the OKTIMAS memory layer under the DataHub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datahub_memory_search(query: str, namespace: str = "datahub", k: int = 3) -> list:
    """Search OKTIMAS memory for DataHub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datahub_get_info() -> dict:
    """Return DataHub integration info for discovery/registry."""
    info = {
        "name": "DataHub",
        "repo": "https://github.com/datahub-project/datahub",
        "license": "Apache-2.0",
        "package": "acryl-datahub",
        "available": _DATAHUB_AVAILABLE,
        "load_error": _DATAHUB_IMPORT_ERROR,
        "capabilities": [
            "is_datahub_available",
            "datahub_memory_add",
            "datahub_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_datahub_available",
    "datahub_memory_add",
    "datahub_memory_search",
    "datahub_get_info",
]

if _DATAHUB_AVAILABLE:
    _logger.info("DataHub integration loaded")
else:
    _logger.debug("DataHub not available - no-op bridge")
