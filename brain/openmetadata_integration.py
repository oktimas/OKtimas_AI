"""OpenMetadata integration for OKTIMAS.

Metadata ingestion and catalog client.
https://github.com/open-metadata/OpenMetadata

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENMETADATA_AVAILABLE = False
_OPENMETADATA_IMPORT_ERROR = None
try:
    import metadata  # type: ignore
    _OPENMETADATA_AVAILABLE = True
    _OPENMETADATA_IMPORT_ERROR = None
except Exception as exc:
    _OPENMETADATA_AVAILABLE = False
    _OPENMETADATA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openmetadata")
_ENV_REQUIRED = ('OPENMETADATA_HOST',)


def is_openmetadata_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENMETADATA_AVAILABLE


def openmetadata_memory_add(text: str, namespace: str = "openmetadata") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMetadata namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmetadata_memory_search(query: str, namespace: str = "openmetadata", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMetadata notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmetadata_get_info() -> dict:
    """Return OpenMetadata integration info for discovery/registry."""
    info = {
        "name": "OpenMetadata",
        "repo": "https://github.com/open-metadata/OpenMetadata",
        "license": "Apache-2.0",
        "package": "openmetadata-ingestion",
        "available": _OPENMETADATA_AVAILABLE,
        "load_error": _OPENMETADATA_IMPORT_ERROR,
        "capabilities": [
            "is_openmetadata_available",
            "openmetadata_memory_add",
            "openmetadata_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openmetadata_available",
    "openmetadata_memory_add",
    "openmetadata_memory_search",
    "openmetadata_get_info",
]

if _OPENMETADATA_AVAILABLE:
    _logger.info("OpenMetadata integration loaded")
else:
    _logger.debug("OpenMetadata not available - no-op bridge")
