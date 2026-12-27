"""microsoft/CameraTraps integration for OKTIMAS.

microsoft/CameraTraps (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/CameraTraps

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_CAMERATRAPS_URL',)
_MICROSOFT_CAMERATRAPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_CAMERATRAPS_ENDPOINT = _val
        break
_MICROSOFT_CAMERATRAPS_AVAILABLE = bool(_MICROSOFT_CAMERATRAPS_ENDPOINT)
_MICROSOFT_CAMERATRAPS_IMPORT_ERROR = None if _MICROSOFT_CAMERATRAPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the microsoft/CameraTraps adapter"
)


_logger = logging.getLogger("oktimas.microsoft_cameratraps")


def is_microsoft_cameratraps_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_CAMERATRAPS_AVAILABLE


def microsoft_cameratraps_memory_add(text: str, namespace: str = "microsoft_cameratraps") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/CameraTraps namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_cameratraps_memory_search(query: str, namespace: str = "microsoft_cameratraps", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/CameraTraps notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_cameratraps_get_info() -> dict:
    """Return microsoft/CameraTraps integration info for discovery/registry."""
    return {
        "name": "microsoft/CameraTraps",
        "repo": "https://github.com/microsoft/CameraTraps",
        "license": "unverified",
        "kind": "adapter",
        "available": _MICROSOFT_CAMERATRAPS_AVAILABLE,
        "load_error": _MICROSOFT_CAMERATRAPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_cameratraps_available",
            "microsoft_cameratraps_memory_add",
            "microsoft_cameratraps_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_cameratraps_available",
    "microsoft_cameratraps_memory_add",
    "microsoft_cameratraps_memory_search",
    "microsoft_cameratraps_get_info",
]

if _MICROSOFT_CAMERATRAPS_AVAILABLE:
    _logger.info("microsoft/CameraTraps adapter configured")
else:
    _logger.debug("microsoft/CameraTraps adapter not configured")
