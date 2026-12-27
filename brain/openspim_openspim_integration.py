"""OpenSPIM/OpenSPIM integration for OKTIMAS.

OpenSPIM/OpenSPIM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSPIM/OpenSPIM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSPIM_OPENSPIM_URL',)
_OPENSPIM_OPENSPIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSPIM_OPENSPIM_ENDPOINT = _val
        break
_OPENSPIM_OPENSPIM_AVAILABLE = bool(_OPENSPIM_OPENSPIM_ENDPOINT)
_OPENSPIM_OPENSPIM_IMPORT_ERROR = None if _OPENSPIM_OPENSPIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSPIM/OpenSPIM adapter"
)


_logger = logging.getLogger("oktimas.openspim_openspim")


def is_openspim_openspim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSPIM_OPENSPIM_AVAILABLE


def openspim_openspim_memory_add(text: str, namespace: str = "openspim_openspim") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSPIM/OpenSPIM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openspim_openspim_memory_search(query: str, namespace: str = "openspim_openspim", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSPIM/OpenSPIM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openspim_openspim_get_info() -> dict:
    """Return OpenSPIM/OpenSPIM integration info for discovery/registry."""
    return {
        "name": "OpenSPIM/OpenSPIM",
        "repo": "https://github.com/OpenSPIM/OpenSPIM",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSPIM_OPENSPIM_AVAILABLE,
        "load_error": _OPENSPIM_OPENSPIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openspim_openspim_available",
            "openspim_openspim_memory_add",
            "openspim_openspim_memory_search",
        ],
    }


__all__ = [
    "is_openspim_openspim_available",
    "openspim_openspim_memory_add",
    "openspim_openspim_memory_search",
    "openspim_openspim_get_info",
]

if _OPENSPIM_OPENSPIM_AVAILABLE:
    _logger.info("OpenSPIM/OpenSPIM adapter configured")
else:
    _logger.debug("OpenSPIM/OpenSPIM adapter not configured")
