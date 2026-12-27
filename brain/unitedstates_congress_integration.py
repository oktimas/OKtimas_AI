"""unitedstates/congress integration for OKTIMAS.

unitedstates/congress (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unitedstates/congress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNITEDSTATES_CONGRESS_URL',)
_UNITEDSTATES_CONGRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNITEDSTATES_CONGRESS_ENDPOINT = _val
        break
_UNITEDSTATES_CONGRESS_AVAILABLE = bool(_UNITEDSTATES_CONGRESS_ENDPOINT)
_UNITEDSTATES_CONGRESS_IMPORT_ERROR = None if _UNITEDSTATES_CONGRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the unitedstates/congress adapter"
)


_logger = logging.getLogger("oktimas.unitedstates_congress")


def is_unitedstates_congress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNITEDSTATES_CONGRESS_AVAILABLE


def unitedstates_congress_memory_add(text: str, namespace: str = "unitedstates_congress") -> str:
    """Store a note in the OKTIMAS memory layer under the unitedstates/congress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unitedstates_congress_memory_search(query: str, namespace: str = "unitedstates_congress", k: int = 3) -> list:
    """Search OKTIMAS memory for unitedstates/congress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unitedstates_congress_get_info() -> dict:
    """Return unitedstates/congress integration info for discovery/registry."""
    return {
        "name": "unitedstates/congress",
        "repo": "https://github.com/unitedstates/congress",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNITEDSTATES_CONGRESS_AVAILABLE,
        "load_error": _UNITEDSTATES_CONGRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unitedstates_congress_available",
            "unitedstates_congress_memory_add",
            "unitedstates_congress_memory_search",
        ],
    }


__all__ = [
    "is_unitedstates_congress_available",
    "unitedstates_congress_memory_add",
    "unitedstates_congress_memory_search",
    "unitedstates_congress_get_info",
]

if _UNITEDSTATES_CONGRESS_AVAILABLE:
    _logger.info("unitedstates/congress adapter configured")
else:
    _logger.debug("unitedstates/congress adapter not configured")
