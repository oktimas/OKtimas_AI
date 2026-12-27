"""Apache Pulsar integration for OKTIMAS.

Apache Pulsar (Apache-2.0) [B285] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/pulsar

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PULSAR_AVAILABLE = False
_PULSAR_IMPORT_ERROR = None
try:
    import pulsar  # type: ignore
    _PULSAR_AVAILABLE = True
    _PULSAR_IMPORT_ERROR = None
except Exception as exc:
    _PULSAR_AVAILABLE = False
    _PULSAR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pulsar")
_ENV_REQUIRED = ('PULSAR_URL',)


def is_pulsar_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PULSAR_AVAILABLE


def pulsar_memory_add(text: str, namespace: str = "pulsar") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Pulsar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pulsar_memory_search(query: str, namespace: str = "pulsar", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Pulsar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pulsar_get_info() -> dict:
    """Return Apache Pulsar integration info for discovery/registry."""
    info = {
        "name": "Apache Pulsar",
        "repo": "https://github.com/apache/pulsar",
        "license": "Apache-2.0",
        "package": "pulsar-client",
        "available": _PULSAR_AVAILABLE,
        "load_error": _PULSAR_IMPORT_ERROR,
        "capabilities": [
            "is_pulsar_available",
            "pulsar_memory_add",
            "pulsar_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pulsar_available",
    "pulsar_memory_add",
    "pulsar_memory_search",
    "pulsar_get_info",
]

if _PULSAR_AVAILABLE:
    _logger.info("Apache Pulsar integration loaded")
else:
    _logger.debug("Apache Pulsar not available - no-op bridge")
