"""nexusflowai/NexusRaven-V2 integration for OKTIMAS.

nexusflowai/NexusRaven-V2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nexusflowai/NexusRaven-V2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXUSFLOWAI_NEXUSRAVEN_V2_URL',)
_NEXUSFLOWAI_NEXUSRAVEN_V2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXUSFLOWAI_NEXUSRAVEN_V2_ENDPOINT = _val
        break
_NEXUSFLOWAI_NEXUSRAVEN_V2_AVAILABLE = bool(_NEXUSFLOWAI_NEXUSRAVEN_V2_ENDPOINT)
_NEXUSFLOWAI_NEXUSRAVEN_V2_IMPORT_ERROR = None if _NEXUSFLOWAI_NEXUSRAVEN_V2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nexusflowai/NexusRaven-V2 adapter"
)


_logger = logging.getLogger("oktimas.nexusflowai_nexusraven_v2")


def is_nexusflowai_nexusraven_v2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXUSFLOWAI_NEXUSRAVEN_V2_AVAILABLE


def nexusflowai_nexusraven_v2_memory_add(text: str, namespace: str = "nexusflowai_nexusraven_v2") -> str:
    """Store a note in the OKTIMAS memory layer under the nexusflowai/NexusRaven-V2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nexusflowai_nexusraven_v2_memory_search(query: str, namespace: str = "nexusflowai_nexusraven_v2", k: int = 3) -> list:
    """Search OKTIMAS memory for nexusflowai/NexusRaven-V2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nexusflowai_nexusraven_v2_get_info() -> dict:
    """Return nexusflowai/NexusRaven-V2 integration info for discovery/registry."""
    return {
        "name": "nexusflowai/NexusRaven-V2",
        "repo": "https://github.com/nexusflowai/NexusRaven-V2",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXUSFLOWAI_NEXUSRAVEN_V2_AVAILABLE,
        "load_error": _NEXUSFLOWAI_NEXUSRAVEN_V2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nexusflowai_nexusraven_v2_available",
            "nexusflowai_nexusraven_v2_memory_add",
            "nexusflowai_nexusraven_v2_memory_search",
        ],
    }


__all__ = [
    "is_nexusflowai_nexusraven_v2_available",
    "nexusflowai_nexusraven_v2_memory_add",
    "nexusflowai_nexusraven_v2_memory_search",
    "nexusflowai_nexusraven_v2_get_info",
]

if _NEXUSFLOWAI_NEXUSRAVEN_V2_AVAILABLE:
    _logger.info("nexusflowai/NexusRaven-V2 adapter configured")
else:
    _logger.debug("nexusflowai/NexusRaven-V2 adapter not configured")
