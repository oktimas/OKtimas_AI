"""TheHive-Project/Cortex integration for OKTIMAS.

TheHive-Project/Cortex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheHive-Project/Cortex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THEHIVE_PROJECT_CORTEX_URL',)
_THEHIVE_PROJECT_CORTEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THEHIVE_PROJECT_CORTEX_ENDPOINT = _val
        break
_THEHIVE_PROJECT_CORTEX_AVAILABLE = bool(_THEHIVE_PROJECT_CORTEX_ENDPOINT)
_THEHIVE_PROJECT_CORTEX_IMPORT_ERROR = None if _THEHIVE_PROJECT_CORTEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TheHive-Project/Cortex adapter"
)


_logger = logging.getLogger("oktimas.thehive_project_cortex")


def is_thehive_project_cortex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THEHIVE_PROJECT_CORTEX_AVAILABLE


def thehive_project_cortex_memory_add(text: str, namespace: str = "thehive_project_cortex") -> str:
    """Store a note in the OKTIMAS memory layer under the TheHive-Project/Cortex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thehive_project_cortex_memory_search(query: str, namespace: str = "thehive_project_cortex", k: int = 3) -> list:
    """Search OKTIMAS memory for TheHive-Project/Cortex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thehive_project_cortex_get_info() -> dict:
    """Return TheHive-Project/Cortex integration info for discovery/registry."""
    return {
        "name": "TheHive-Project/Cortex",
        "repo": "https://github.com/TheHive-Project/Cortex",
        "license": "unverified",
        "kind": "adapter",
        "available": _THEHIVE_PROJECT_CORTEX_AVAILABLE,
        "load_error": _THEHIVE_PROJECT_CORTEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thehive_project_cortex_available",
            "thehive_project_cortex_memory_add",
            "thehive_project_cortex_memory_search",
        ],
    }


__all__ = [
    "is_thehive_project_cortex_available",
    "thehive_project_cortex_memory_add",
    "thehive_project_cortex_memory_search",
    "thehive_project_cortex_get_info",
]

if _THEHIVE_PROJECT_CORTEX_AVAILABLE:
    _logger.info("TheHive-Project/Cortex adapter configured")
else:
    _logger.debug("TheHive-Project/Cortex adapter not configured")
