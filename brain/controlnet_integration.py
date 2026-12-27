"""ControlNet integration for OKTIMAS.

ControlNet (unverified) [912] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lllyasviel/ControlNet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CONTROLNET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTROLNET_ENDPOINT = _val
        break
_CONTROLNET_AVAILABLE = bool(_CONTROLNET_ENDPOINT)
_CONTROLNET_IMPORT_ERROR = None if _CONTROLNET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ControlNet adapter"
)


_logger = logging.getLogger("oktimas.controlnet")


def is_controlnet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTROLNET_AVAILABLE


def controlnet_memory_add(text: str, namespace: str = "controlnet") -> str:
    """Store a note in the OKTIMAS memory layer under the ControlNet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def controlnet_memory_search(query: str, namespace: str = "controlnet", k: int = 3) -> list:
    """Search OKTIMAS memory for ControlNet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def controlnet_get_info() -> dict:
    """Return ControlNet integration info for discovery/registry."""
    return {
        "name": "ControlNet",
        "repo": "https://github.com/lllyasviel/ControlNet",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTROLNET_AVAILABLE,
        "load_error": _CONTROLNET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_controlnet_available",
            "controlnet_memory_add",
            "controlnet_memory_search",
        ],
    }


__all__ = [
    "is_controlnet_available",
    "controlnet_memory_add",
    "controlnet_memory_search",
    "controlnet_get_info",
]

if _CONTROLNET_AVAILABLE:
    _logger.info("ControlNet adapter configured")
else:
    _logger.debug("ControlNet adapter not configured")
