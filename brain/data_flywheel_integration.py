"""data-flywheel integration for OKTIMAS.

data-flywheel (unverified) [1518] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-AI-Blueprints/data-flywheel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DATA_FLYWHEEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATA_FLYWHEEL_ENDPOINT = _val
        break
_DATA_FLYWHEEL_AVAILABLE = bool(_DATA_FLYWHEEL_ENDPOINT)
_DATA_FLYWHEEL_IMPORT_ERROR = None if _DATA_FLYWHEEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the data-flywheel adapter"
)


_logger = logging.getLogger("oktimas.data_flywheel")


def is_data_flywheel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATA_FLYWHEEL_AVAILABLE


def data_flywheel_memory_add(text: str, namespace: str = "data_flywheel") -> str:
    """Store a note in the OKTIMAS memory layer under the data-flywheel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def data_flywheel_memory_search(query: str, namespace: str = "data_flywheel", k: int = 3) -> list:
    """Search OKTIMAS memory for data-flywheel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def data_flywheel_get_info() -> dict:
    """Return data-flywheel integration info for discovery/registry."""
    return {
        "name": "data-flywheel",
        "repo": "https://github.com/NVIDIA-AI-Blueprints/data-flywheel",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATA_FLYWHEEL_AVAILABLE,
        "load_error": _DATA_FLYWHEEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_data_flywheel_available",
            "data_flywheel_memory_add",
            "data_flywheel_memory_search",
        ],
    }


__all__ = [
    "is_data_flywheel_available",
    "data_flywheel_memory_add",
    "data_flywheel_memory_search",
    "data_flywheel_get_info",
]

if _DATA_FLYWHEEL_AVAILABLE:
    _logger.info("data-flywheel adapter configured")
else:
    _logger.debug("data-flywheel adapter not configured")
