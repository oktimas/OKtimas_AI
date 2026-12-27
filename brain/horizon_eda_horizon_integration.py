"""horizon-eda/horizon integration for OKTIMAS.

horizon-eda/horizon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/horizon-eda/horizon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HORIZON_EDA_HORIZON_URL',)
_HORIZON_EDA_HORIZON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HORIZON_EDA_HORIZON_ENDPOINT = _val
        break
_HORIZON_EDA_HORIZON_AVAILABLE = bool(_HORIZON_EDA_HORIZON_ENDPOINT)
_HORIZON_EDA_HORIZON_IMPORT_ERROR = None if _HORIZON_EDA_HORIZON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the horizon-eda/horizon adapter"
)


_logger = logging.getLogger("oktimas.horizon_eda_horizon")


def is_horizon_eda_horizon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HORIZON_EDA_HORIZON_AVAILABLE


def horizon_eda_horizon_memory_add(text: str, namespace: str = "horizon_eda_horizon") -> str:
    """Store a note in the OKTIMAS memory layer under the horizon-eda/horizon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def horizon_eda_horizon_memory_search(query: str, namespace: str = "horizon_eda_horizon", k: int = 3) -> list:
    """Search OKTIMAS memory for horizon-eda/horizon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def horizon_eda_horizon_get_info() -> dict:
    """Return horizon-eda/horizon integration info for discovery/registry."""
    return {
        "name": "horizon-eda/horizon",
        "repo": "https://github.com/horizon-eda/horizon",
        "license": "unverified",
        "kind": "adapter",
        "available": _HORIZON_EDA_HORIZON_AVAILABLE,
        "load_error": _HORIZON_EDA_HORIZON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_horizon_eda_horizon_available",
            "horizon_eda_horizon_memory_add",
            "horizon_eda_horizon_memory_search",
        ],
    }


__all__ = [
    "is_horizon_eda_horizon_available",
    "horizon_eda_horizon_memory_add",
    "horizon_eda_horizon_memory_search",
    "horizon_eda_horizon_get_info",
]

if _HORIZON_EDA_HORIZON_AVAILABLE:
    _logger.info("horizon-eda/horizon adapter configured")
else:
    _logger.debug("horizon-eda/horizon adapter not configured")
