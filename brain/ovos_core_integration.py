"""ovos-core integration for OKTIMAS.

ovos-core (license Apache-2.0) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenVoiceOS/ovos-core

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OVOS_CORE_URL',)
_OVOS_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OVOS_CORE_ENDPOINT = _val
        break
_OVOS_CORE_AVAILABLE = bool(_OVOS_CORE_ENDPOINT)
_OVOS_CORE_IMPORT_ERROR = None if _OVOS_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ovos-core adapter"
)


_logger = logging.getLogger("oktimas.ovos_core")


def is_ovos_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OVOS_CORE_AVAILABLE


def ovos_core_memory_add(text: str, namespace: str = "ovos_core") -> str:
    """Store a note in the OKTIMAS memory layer under the ovos-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ovos_core_memory_search(query: str, namespace: str = "ovos_core", k: int = 3) -> list:
    """Search OKTIMAS memory for ovos-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ovos_core_get_info() -> dict:
    """Return ovos-core integration info for discovery/registry."""
    return {
        "name": "ovos-core",
        "repo": "https://github.com/OpenVoiceOS/ovos-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _OVOS_CORE_AVAILABLE,
        "load_error": _OVOS_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ovos_core_available",
            "ovos_core_memory_add",
            "ovos_core_memory_search",
        ],
    }


__all__ = [
    "is_ovos_core_available",
    "ovos_core_memory_add",
    "ovos_core_memory_search",
    "ovos_core_get_info",
]

if _OVOS_CORE_AVAILABLE:
    _logger.info("ovos-core adapter configured")
else:
    _logger.debug("ovos-core adapter not configured")
