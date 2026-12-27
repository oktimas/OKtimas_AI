"""Hono integration for OKTIMAS.

Hono (unverified) [504] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/honojs/hono

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HONO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HONO_ENDPOINT = _val
        break
_HONO_AVAILABLE = bool(_HONO_ENDPOINT)
_HONO_IMPORT_ERROR = None if _HONO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hono adapter"
)


_logger = logging.getLogger("oktimas.hono")


def is_hono_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HONO_AVAILABLE


def hono_memory_add(text: str, namespace: str = "hono") -> str:
    """Store a note in the OKTIMAS memory layer under the Hono namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hono_memory_search(query: str, namespace: str = "hono", k: int = 3) -> list:
    """Search OKTIMAS memory for Hono notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hono_get_info() -> dict:
    """Return Hono integration info for discovery/registry."""
    return {
        "name": "Hono",
        "repo": "https://github.com/honojs/hono",
        "license": "unverified",
        "kind": "adapter",
        "available": _HONO_AVAILABLE,
        "load_error": _HONO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hono_available",
            "hono_memory_add",
            "hono_memory_search",
        ],
    }


__all__ = [
    "is_hono_available",
    "hono_memory_add",
    "hono_memory_search",
    "hono_get_info",
]

if _HONO_AVAILABLE:
    _logger.info("Hono adapter configured")
else:
    _logger.debug("Hono adapter not configured")
