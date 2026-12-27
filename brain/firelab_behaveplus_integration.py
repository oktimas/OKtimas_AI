"""firelab/behaveplus integration for OKTIMAS.

firelab/behaveplus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firelab/behaveplus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRELAB_BEHAVEPLUS_URL',)
_FIRELAB_BEHAVEPLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRELAB_BEHAVEPLUS_ENDPOINT = _val
        break
_FIRELAB_BEHAVEPLUS_AVAILABLE = bool(_FIRELAB_BEHAVEPLUS_ENDPOINT)
_FIRELAB_BEHAVEPLUS_IMPORT_ERROR = None if _FIRELAB_BEHAVEPLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firelab/behaveplus adapter"
)


_logger = logging.getLogger("oktimas.firelab_behaveplus")


def is_firelab_behaveplus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRELAB_BEHAVEPLUS_AVAILABLE


def firelab_behaveplus_memory_add(text: str, namespace: str = "firelab_behaveplus") -> str:
    """Store a note in the OKTIMAS memory layer under the firelab/behaveplus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firelab_behaveplus_memory_search(query: str, namespace: str = "firelab_behaveplus", k: int = 3) -> list:
    """Search OKTIMAS memory for firelab/behaveplus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firelab_behaveplus_get_info() -> dict:
    """Return firelab/behaveplus integration info for discovery/registry."""
    return {
        "name": "firelab/behaveplus",
        "repo": "https://github.com/firelab/behaveplus",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRELAB_BEHAVEPLUS_AVAILABLE,
        "load_error": _FIRELAB_BEHAVEPLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firelab_behaveplus_available",
            "firelab_behaveplus_memory_add",
            "firelab_behaveplus_memory_search",
        ],
    }


__all__ = [
    "is_firelab_behaveplus_available",
    "firelab_behaveplus_memory_add",
    "firelab_behaveplus_memory_search",
    "firelab_behaveplus_get_info",
]

if _FIRELAB_BEHAVEPLUS_AVAILABLE:
    _logger.info("firelab/behaveplus adapter configured")
else:
    _logger.debug("firelab/behaveplus adapter not configured")
