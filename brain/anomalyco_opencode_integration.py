"""opencode integration for OKTIMAS.

opencode (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anomalyco/opencode

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANOMALYCO_OPENCODE_URL',)
_ANOMALYCO_OPENCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANOMALYCO_OPENCODE_ENDPOINT = _val
        break
_ANOMALYCO_OPENCODE_AVAILABLE = bool(_ANOMALYCO_OPENCODE_ENDPOINT)
_ANOMALYCO_OPENCODE_IMPORT_ERROR = None if _ANOMALYCO_OPENCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencode adapter"
)


_logger = logging.getLogger("oktimas.anomalyco_opencode")


def is_anomalyco_opencode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANOMALYCO_OPENCODE_AVAILABLE


def anomalyco_opencode_memory_add(text: str, namespace: str = "anomalyco_opencode") -> str:
    """Store a note in the OKTIMAS memory layer under the opencode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anomalyco_opencode_memory_search(query: str, namespace: str = "anomalyco_opencode", k: int = 3) -> list:
    """Search OKTIMAS memory for opencode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anomalyco_opencode_get_info() -> dict:
    """Return opencode integration info for discovery/registry."""
    return {
        "name": "opencode",
        "repo": "https://github.com/anomalyco/opencode",
        "license": "MIT",
        "kind": "adapter",
        "available": _ANOMALYCO_OPENCODE_AVAILABLE,
        "load_error": _ANOMALYCO_OPENCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anomalyco_opencode_available",
            "anomalyco_opencode_memory_add",
            "anomalyco_opencode_memory_search",
        ],
    }


__all__ = [
    "is_anomalyco_opencode_available",
    "anomalyco_opencode_memory_add",
    "anomalyco_opencode_memory_search",
    "anomalyco_opencode_get_info",
]

if _ANOMALYCO_OPENCODE_AVAILABLE:
    _logger.info("opencode adapter configured")
else:
    _logger.debug("opencode adapter not configured")
