"""openpilot integration for OKTIMAS.

ADAS stack (hardware specific).
https://github.com/commaai/openpilot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPILOT_DIR',)
_OPENPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPILOT_ENDPOINT = _val
        break
_OPENPILOT_AVAILABLE = bool(_OPENPILOT_ENDPOINT)
_OPENPILOT_IMPORT_ERROR = None if _OPENPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openpilot adapter"
)


_logger = logging.getLogger("oktimas.openpilot")


def is_openpilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPILOT_AVAILABLE


def openpilot_memory_add(text: str, namespace: str = "openpilot") -> str:
    """Store a note in the OKTIMAS memory layer under the openpilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openpilot_memory_search(query: str, namespace: str = "openpilot", k: int = 3) -> list:
    """Search OKTIMAS memory for openpilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openpilot_get_info() -> dict:
    """Return openpilot integration info for discovery/registry."""
    return {
        "name": "openpilot",
        "repo": "https://github.com/commaai/openpilot",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENPILOT_AVAILABLE,
        "load_error": _OPENPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openpilot_available",
            "openpilot_memory_add",
            "openpilot_memory_search",
        ],
    }


__all__ = [
    "is_openpilot_available",
    "openpilot_memory_add",
    "openpilot_memory_search",
    "openpilot_get_info",
]

if _OPENPILOT_AVAILABLE:
    _logger.info("openpilot adapter configured")
else:
    _logger.debug("openpilot adapter not configured")
