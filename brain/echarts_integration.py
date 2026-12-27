"""Apache ECharts integration for OKTIMAS.

Apache ECharts (Apache-2.0) [B313] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/echarts

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECHARTS_DIR',)
_ECHARTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECHARTS_ENDPOINT = _val
        break
_ECHARTS_AVAILABLE = bool(_ECHARTS_ENDPOINT)
_ECHARTS_IMPORT_ERROR = None if _ECHARTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache ECharts adapter"
)


_logger = logging.getLogger("oktimas.echarts")


def is_echarts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECHARTS_AVAILABLE


def echarts_memory_add(text: str, namespace: str = "echarts") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache ECharts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def echarts_memory_search(query: str, namespace: str = "echarts", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache ECharts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def echarts_get_info() -> dict:
    """Return Apache ECharts integration info for discovery/registry."""
    return {
        "name": "Apache ECharts",
        "repo": "https://github.com/apache/echarts",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ECHARTS_AVAILABLE,
        "load_error": _ECHARTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_echarts_available",
            "echarts_memory_add",
            "echarts_memory_search",
        ],
    }


__all__ = [
    "is_echarts_available",
    "echarts_memory_add",
    "echarts_memory_search",
    "echarts_get_info",
]

if _ECHARTS_AVAILABLE:
    _logger.info("Apache ECharts adapter configured")
else:
    _logger.debug("Apache ECharts adapter not configured")
