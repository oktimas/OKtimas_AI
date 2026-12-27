"""ZeusLN/zeus integration for OKTIMAS.

ZeusLN/zeus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ZeusLN/zeus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEUSLN_ZEUS_URL',)
_ZEUSLN_ZEUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEUSLN_ZEUS_ENDPOINT = _val
        break
_ZEUSLN_ZEUS_AVAILABLE = bool(_ZEUSLN_ZEUS_ENDPOINT)
_ZEUSLN_ZEUS_IMPORT_ERROR = None if _ZEUSLN_ZEUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ZeusLN/zeus adapter"
)


_logger = logging.getLogger("oktimas.zeusln_zeus")


def is_zeusln_zeus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEUSLN_ZEUS_AVAILABLE


def zeusln_zeus_memory_add(text: str, namespace: str = "zeusln_zeus") -> str:
    """Store a note in the OKTIMAS memory layer under the ZeusLN/zeus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zeusln_zeus_memory_search(query: str, namespace: str = "zeusln_zeus", k: int = 3) -> list:
    """Search OKTIMAS memory for ZeusLN/zeus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zeusln_zeus_get_info() -> dict:
    """Return ZeusLN/zeus integration info for discovery/registry."""
    return {
        "name": "ZeusLN/zeus",
        "repo": "https://github.com/ZeusLN/zeus",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEUSLN_ZEUS_AVAILABLE,
        "load_error": _ZEUSLN_ZEUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zeusln_zeus_available",
            "zeusln_zeus_memory_add",
            "zeusln_zeus_memory_search",
        ],
    }


__all__ = [
    "is_zeusln_zeus_available",
    "zeusln_zeus_memory_add",
    "zeusln_zeus_memory_search",
    "zeusln_zeus_get_info",
]

if _ZEUSLN_ZEUS_AVAILABLE:
    _logger.info("ZeusLN/zeus adapter configured")
else:
    _logger.debug("ZeusLN/zeus adapter not configured")
