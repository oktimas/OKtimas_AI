"""OpenVLA integration for OKTIMAS.

Vision-language-action model (GPU).
https://github.com/openvla/openvla

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVLA_DIR',)
_OPENVLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVLA_ENDPOINT = _val
        break
_OPENVLA_AVAILABLE = bool(_OPENVLA_ENDPOINT)
_OPENVLA_IMPORT_ERROR = None if _OPENVLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenVLA adapter"
)


_logger = logging.getLogger("oktimas.openvla")


def is_openvla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVLA_AVAILABLE


def openvla_memory_add(text: str, namespace: str = "openvla") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenVLA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvla_memory_search(query: str, namespace: str = "openvla", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenVLA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvla_get_info() -> dict:
    """Return OpenVLA integration info for discovery/registry."""
    return {
        "name": "OpenVLA",
        "repo": "https://github.com/openvla/openvla",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVLA_AVAILABLE,
        "load_error": _OPENVLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvla_available",
            "openvla_memory_add",
            "openvla_memory_search",
        ],
    }


__all__ = [
    "is_openvla_available",
    "openvla_memory_add",
    "openvla_memory_search",
    "openvla_get_info",
]

if _OPENVLA_AVAILABLE:
    _logger.info("OpenVLA adapter configured")
else:
    _logger.debug("OpenVLA adapter not configured")
