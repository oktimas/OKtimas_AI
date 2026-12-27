"""11ty/eleventy integration for OKTIMAS.

11ty/eleventy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/11ty/eleventy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_11TY_ELEVENTY_URL',)
_R_11TY_ELEVENTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_11TY_ELEVENTY_ENDPOINT = _val
        break
_R_11TY_ELEVENTY_AVAILABLE = bool(_R_11TY_ELEVENTY_ENDPOINT)
_R_11TY_ELEVENTY_IMPORT_ERROR = None if _R_11TY_ELEVENTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 11ty/eleventy adapter"
)


_logger = logging.getLogger("oktimas.r_11ty_eleventy")


def is_r_11ty_eleventy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_11TY_ELEVENTY_AVAILABLE


def r_11ty_eleventy_memory_add(text: str, namespace: str = "r_11ty_eleventy") -> str:
    """Store a note in the OKTIMAS memory layer under the 11ty/eleventy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_11ty_eleventy_memory_search(query: str, namespace: str = "r_11ty_eleventy", k: int = 3) -> list:
    """Search OKTIMAS memory for 11ty/eleventy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_11ty_eleventy_get_info() -> dict:
    """Return 11ty/eleventy integration info for discovery/registry."""
    return {
        "name": "11ty/eleventy",
        "repo": "https://github.com/11ty/eleventy",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_11TY_ELEVENTY_AVAILABLE,
        "load_error": _R_11TY_ELEVENTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_11ty_eleventy_available",
            "r_11ty_eleventy_memory_add",
            "r_11ty_eleventy_memory_search",
        ],
    }


__all__ = [
    "is_r_11ty_eleventy_available",
    "r_11ty_eleventy_memory_add",
    "r_11ty_eleventy_memory_search",
    "r_11ty_eleventy_get_info",
]

if _R_11TY_ELEVENTY_AVAILABLE:
    _logger.info("11ty/eleventy adapter configured")
else:
    _logger.debug("11ty/eleventy adapter not configured")
