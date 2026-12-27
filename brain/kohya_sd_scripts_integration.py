"""kohya sd-scripts integration for OKTIMAS.

kohya sd-scripts (unverified) [559] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kohya-ss/sd-scripts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOHYA_SD_SCRIPTS_URL',)
_KOHYA_SD_SCRIPTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOHYA_SD_SCRIPTS_ENDPOINT = _val
        break
_KOHYA_SD_SCRIPTS_AVAILABLE = bool(_KOHYA_SD_SCRIPTS_ENDPOINT)
_KOHYA_SD_SCRIPTS_IMPORT_ERROR = None if _KOHYA_SD_SCRIPTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kohya sd-scripts adapter"
)


_logger = logging.getLogger("oktimas.kohya_sd_scripts")


def is_kohya_sd_scripts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOHYA_SD_SCRIPTS_AVAILABLE


def kohya_sd_scripts_memory_add(text: str, namespace: str = "kohya_sd_scripts") -> str:
    """Store a note in the OKTIMAS memory layer under the kohya sd-scripts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kohya_sd_scripts_memory_search(query: str, namespace: str = "kohya_sd_scripts", k: int = 3) -> list:
    """Search OKTIMAS memory for kohya sd-scripts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kohya_sd_scripts_get_info() -> dict:
    """Return kohya sd-scripts integration info for discovery/registry."""
    return {
        "name": "kohya sd-scripts",
        "repo": "https://github.com/kohya-ss/sd-scripts",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOHYA_SD_SCRIPTS_AVAILABLE,
        "load_error": _KOHYA_SD_SCRIPTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kohya_sd_scripts_available",
            "kohya_sd_scripts_memory_add",
            "kohya_sd_scripts_memory_search",
        ],
    }


__all__ = [
    "is_kohya_sd_scripts_available",
    "kohya_sd_scripts_memory_add",
    "kohya_sd_scripts_memory_search",
    "kohya_sd_scripts_get_info",
]

if _KOHYA_SD_SCRIPTS_AVAILABLE:
    _logger.info("kohya sd-scripts adapter configured")
else:
    _logger.debug("kohya sd-scripts adapter not configured")
