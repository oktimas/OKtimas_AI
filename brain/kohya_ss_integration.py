"""bmaltais/kohya_ss integration for OKTIMAS.

bmaltais/kohya_ss (Apache-2.0) [1650] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bmaltais/kohya_ss

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOHYA_SS_URL',)
_KOHYA_SS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOHYA_SS_ENDPOINT = _val
        break
_KOHYA_SS_AVAILABLE = bool(_KOHYA_SS_ENDPOINT)
_KOHYA_SS_IMPORT_ERROR = None if _KOHYA_SS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bmaltais/kohya_ss adapter"
)


_logger = logging.getLogger("oktimas.kohya_ss")


def is_kohya_ss_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOHYA_SS_AVAILABLE


def kohya_ss_memory_add(text: str, namespace: str = "kohya_ss") -> str:
    """Store a note in the OKTIMAS memory layer under the bmaltais/kohya_ss namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kohya_ss_memory_search(query: str, namespace: str = "kohya_ss", k: int = 3) -> list:
    """Search OKTIMAS memory for bmaltais/kohya_ss notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kohya_ss_get_info() -> dict:
    """Return bmaltais/kohya_ss integration info for discovery/registry."""
    return {
        "name": "bmaltais/kohya_ss",
        "repo": "https://github.com/bmaltais/kohya_ss",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KOHYA_SS_AVAILABLE,
        "load_error": _KOHYA_SS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kohya_ss_available",
            "kohya_ss_memory_add",
            "kohya_ss_memory_search",
        ],
    }


__all__ = [
    "is_kohya_ss_available",
    "kohya_ss_memory_add",
    "kohya_ss_memory_search",
    "kohya_ss_get_info",
]

if _KOHYA_SS_AVAILABLE:
    _logger.info("bmaltais/kohya_ss adapter configured")
else:
    _logger.debug("bmaltais/kohya_ss adapter not configured")
