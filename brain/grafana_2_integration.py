"""Grafana integration for OKTIMAS.

Grafana (unverified) [1182] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grafana/grafana

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GRAFANA_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAFANA_2_ENDPOINT = _val
        break
_GRAFANA_2_AVAILABLE = bool(_GRAFANA_2_ENDPOINT)
_GRAFANA_2_IMPORT_ERROR = None if _GRAFANA_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grafana adapter"
)


_logger = logging.getLogger("oktimas.grafana_2")


def is_grafana_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAFANA_2_AVAILABLE


def grafana_2_memory_add(text: str, namespace: str = "grafana_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Grafana namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grafana_2_memory_search(query: str, namespace: str = "grafana_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Grafana notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grafana_2_get_info() -> dict:
    """Return Grafana integration info for discovery/registry."""
    return {
        "name": "Grafana",
        "repo": "https://github.com/grafana/grafana",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAFANA_2_AVAILABLE,
        "load_error": _GRAFANA_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grafana_2_available",
            "grafana_2_memory_add",
            "grafana_2_memory_search",
        ],
    }


__all__ = [
    "is_grafana_2_available",
    "grafana_2_memory_add",
    "grafana_2_memory_search",
    "grafana_2_get_info",
]

if _GRAFANA_2_AVAILABLE:
    _logger.info("Grafana adapter configured")
else:
    _logger.debug("Grafana adapter not configured")
