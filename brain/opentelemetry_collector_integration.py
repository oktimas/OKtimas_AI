"""OpenTelemetry Collector integration for OKTIMAS.

OpenTelemetry Collector (unverified) [1180] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-telemetry/opentelemetry-collector

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENTELEMETRY_COLLECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTELEMETRY_COLLECTOR_ENDPOINT = _val
        break
_OPENTELEMETRY_COLLECTOR_AVAILABLE = bool(_OPENTELEMETRY_COLLECTOR_ENDPOINT)
_OPENTELEMETRY_COLLECTOR_IMPORT_ERROR = None if _OPENTELEMETRY_COLLECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenTelemetry Collector adapter"
)


_logger = logging.getLogger("oktimas.opentelemetry_collector")


def is_opentelemetry_collector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTELEMETRY_COLLECTOR_AVAILABLE


def opentelemetry_collector_memory_add(text: str, namespace: str = "opentelemetry_collector") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenTelemetry Collector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentelemetry_collector_memory_search(query: str, namespace: str = "opentelemetry_collector", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenTelemetry Collector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentelemetry_collector_get_info() -> dict:
    """Return OpenTelemetry Collector integration info for discovery/registry."""
    return {
        "name": "OpenTelemetry Collector",
        "repo": "https://github.com/open-telemetry/opentelemetry-collector",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTELEMETRY_COLLECTOR_AVAILABLE,
        "load_error": _OPENTELEMETRY_COLLECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentelemetry_collector_available",
            "opentelemetry_collector_memory_add",
            "opentelemetry_collector_memory_search",
        ],
    }


__all__ = [
    "is_opentelemetry_collector_available",
    "opentelemetry_collector_memory_add",
    "opentelemetry_collector_memory_search",
    "opentelemetry_collector_get_info",
]

if _OPENTELEMETRY_COLLECTOR_AVAILABLE:
    _logger.info("OpenTelemetry Collector adapter configured")
else:
    _logger.debug("OpenTelemetry Collector adapter not configured")
