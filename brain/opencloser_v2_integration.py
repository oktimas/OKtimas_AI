"""opencloser-v2 integration for OKTIMAS.

opencloser-v2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/issacops/opencloser-v2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLOSER_V2_URL',)
_OPENCLOSER_V2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLOSER_V2_ENDPOINT = _val
        break
_OPENCLOSER_V2_AVAILABLE = bool(_OPENCLOSER_V2_ENDPOINT)
_OPENCLOSER_V2_IMPORT_ERROR = None if _OPENCLOSER_V2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencloser-v2 adapter"
)


_logger = logging.getLogger("oktimas.opencloser_v2")


def is_opencloser_v2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLOSER_V2_AVAILABLE


def opencloser_v2_memory_add(text: str, namespace: str = "opencloser_v2") -> str:
    """Store a note in the OKTIMAS memory layer under the opencloser-v2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencloser_v2_memory_search(query: str, namespace: str = "opencloser_v2", k: int = 3) -> list:
    """Search OKTIMAS memory for opencloser-v2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencloser_v2_get_info() -> dict:
    """Return opencloser-v2 integration info for discovery/registry."""
    return {
        "name": "opencloser-v2",
        "repo": "https://github.com/issacops/opencloser-v2",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLOSER_V2_AVAILABLE,
        "load_error": _OPENCLOSER_V2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencloser_v2_available",
            "opencloser_v2_memory_add",
            "opencloser_v2_memory_search",
        ],
    }


__all__ = [
    "is_opencloser_v2_available",
    "opencloser_v2_memory_add",
    "opencloser_v2_memory_search",
    "opencloser_v2_get_info",
]

if _OPENCLOSER_V2_AVAILABLE:
    _logger.info("opencloser-v2 adapter configured")
else:
    _logger.debug("opencloser-v2 adapter not configured")
