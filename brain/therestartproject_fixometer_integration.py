"""TheRestartProject/Fixometer integration for OKTIMAS.

TheRestartProject/Fixometer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheRestartProject/Fixometer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THERESTARTPROJECT_FIXOMETER_URL',)
_THERESTARTPROJECT_FIXOMETER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THERESTARTPROJECT_FIXOMETER_ENDPOINT = _val
        break
_THERESTARTPROJECT_FIXOMETER_AVAILABLE = bool(_THERESTARTPROJECT_FIXOMETER_ENDPOINT)
_THERESTARTPROJECT_FIXOMETER_IMPORT_ERROR = None if _THERESTARTPROJECT_FIXOMETER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TheRestartProject/Fixometer adapter"
)


_logger = logging.getLogger("oktimas.therestartproject_fixometer")


def is_therestartproject_fixometer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THERESTARTPROJECT_FIXOMETER_AVAILABLE


def therestartproject_fixometer_memory_add(text: str, namespace: str = "therestartproject_fixometer") -> str:
    """Store a note in the OKTIMAS memory layer under the TheRestartProject/Fixometer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def therestartproject_fixometer_memory_search(query: str, namespace: str = "therestartproject_fixometer", k: int = 3) -> list:
    """Search OKTIMAS memory for TheRestartProject/Fixometer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def therestartproject_fixometer_get_info() -> dict:
    """Return TheRestartProject/Fixometer integration info for discovery/registry."""
    return {
        "name": "TheRestartProject/Fixometer",
        "repo": "https://github.com/TheRestartProject/Fixometer",
        "license": "unverified",
        "kind": "adapter",
        "available": _THERESTARTPROJECT_FIXOMETER_AVAILABLE,
        "load_error": _THERESTARTPROJECT_FIXOMETER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_therestartproject_fixometer_available",
            "therestartproject_fixometer_memory_add",
            "therestartproject_fixometer_memory_search",
        ],
    }


__all__ = [
    "is_therestartproject_fixometer_available",
    "therestartproject_fixometer_memory_add",
    "therestartproject_fixometer_memory_search",
    "therestartproject_fixometer_get_info",
]

if _THERESTARTPROJECT_FIXOMETER_AVAILABLE:
    _logger.info("TheRestartProject/Fixometer adapter configured")
else:
    _logger.debug("TheRestartProject/Fixometer adapter not configured")
