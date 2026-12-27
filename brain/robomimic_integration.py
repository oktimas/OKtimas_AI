"""robomimic integration for OKTIMAS.

robomimic (unverified) [528] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ARISE-Initiative/robomimic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOMIMIC_URL',)
_ROBOMIMIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOMIMIC_ENDPOINT = _val
        break
_ROBOMIMIC_AVAILABLE = bool(_ROBOMIMIC_ENDPOINT)
_ROBOMIMIC_IMPORT_ERROR = None if _ROBOMIMIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the robomimic adapter"
)


_logger = logging.getLogger("oktimas.robomimic")


def is_robomimic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOMIMIC_AVAILABLE


def robomimic_memory_add(text: str, namespace: str = "robomimic") -> str:
    """Store a note in the OKTIMAS memory layer under the robomimic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robomimic_memory_search(query: str, namespace: str = "robomimic", k: int = 3) -> list:
    """Search OKTIMAS memory for robomimic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robomimic_get_info() -> dict:
    """Return robomimic integration info for discovery/registry."""
    return {
        "name": "robomimic",
        "repo": "https://github.com/ARISE-Initiative/robomimic",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOMIMIC_AVAILABLE,
        "load_error": _ROBOMIMIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robomimic_available",
            "robomimic_memory_add",
            "robomimic_memory_search",
        ],
    }


__all__ = [
    "is_robomimic_available",
    "robomimic_memory_add",
    "robomimic_memory_search",
    "robomimic_get_info",
]

if _ROBOMIMIC_AVAILABLE:
    _logger.info("robomimic adapter configured")
else:
    _logger.debug("robomimic adapter not configured")
