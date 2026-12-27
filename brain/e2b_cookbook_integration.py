"""e2b cookbook integration for OKTIMAS.

e2b cookbook (unverified) [23] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e2b-dev/e2b-cookbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('E2B_COOKBOOK_URL',)
_E2B_COOKBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _E2B_COOKBOOK_ENDPOINT = _val
        break
_E2B_COOKBOOK_AVAILABLE = bool(_E2B_COOKBOOK_ENDPOINT)
_E2B_COOKBOOK_IMPORT_ERROR = None if _E2B_COOKBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the e2b cookbook adapter"
)


_logger = logging.getLogger("oktimas.e2b_cookbook")


def is_e2b_cookbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _E2B_COOKBOOK_AVAILABLE


def e2b_cookbook_memory_add(text: str, namespace: str = "e2b_cookbook") -> str:
    """Store a note in the OKTIMAS memory layer under the e2b cookbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e2b_cookbook_memory_search(query: str, namespace: str = "e2b_cookbook", k: int = 3) -> list:
    """Search OKTIMAS memory for e2b cookbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e2b_cookbook_get_info() -> dict:
    """Return e2b cookbook integration info for discovery/registry."""
    return {
        "name": "e2b cookbook",
        "repo": "https://github.com/e2b-dev/e2b-cookbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _E2B_COOKBOOK_AVAILABLE,
        "load_error": _E2B_COOKBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_e2b_cookbook_available",
            "e2b_cookbook_memory_add",
            "e2b_cookbook_memory_search",
        ],
    }


__all__ = [
    "is_e2b_cookbook_available",
    "e2b_cookbook_memory_add",
    "e2b_cookbook_memory_search",
    "e2b_cookbook_get_info",
]

if _E2B_COOKBOOK_AVAILABLE:
    _logger.info("e2b cookbook adapter configured")
else:
    _logger.debug("e2b cookbook adapter not configured")
