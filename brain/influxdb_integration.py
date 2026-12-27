"""InfluxDB integration for OKTIMAS.

InfluxDB (Apache-2.0) [B271] — optional Python package bridge with OKTIMAS memory.
https://github.com/influxdata/influxdb

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INFLUXDB_AVAILABLE = False
_INFLUXDB_IMPORT_ERROR = None
try:
    import influxdb_client  # type: ignore
    _INFLUXDB_AVAILABLE = True
    _INFLUXDB_IMPORT_ERROR = None
except Exception as exc:
    _INFLUXDB_AVAILABLE = False
    _INFLUXDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.influxdb")
_ENV_REQUIRED = ('INFLUX_URL',)


def is_influxdb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INFLUXDB_AVAILABLE


def influxdb_memory_add(text: str, namespace: str = "influxdb") -> str:
    """Store a note in the OKTIMAS memory layer under the InfluxDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def influxdb_memory_search(query: str, namespace: str = "influxdb", k: int = 3) -> list:
    """Search OKTIMAS memory for InfluxDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def influxdb_get_info() -> dict:
    """Return InfluxDB integration info for discovery/registry."""
    info = {
        "name": "InfluxDB",
        "repo": "https://github.com/influxdata/influxdb",
        "license": "Apache-2.0",
        "package": "influxdb-client",
        "available": _INFLUXDB_AVAILABLE,
        "load_error": _INFLUXDB_IMPORT_ERROR,
        "capabilities": [
            "is_influxdb_available",
            "influxdb_memory_add",
            "influxdb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_influxdb_available",
    "influxdb_memory_add",
    "influxdb_memory_search",
    "influxdb_get_info",
]

if _INFLUXDB_AVAILABLE:
    _logger.info("InfluxDB integration loaded")
else:
    _logger.debug("InfluxDB not available - no-op bridge")
