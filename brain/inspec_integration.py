"""inspec integration for OKTIMAS.

inspec (unverified) [1579] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inspec/inspec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INSPEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSPEC_ENDPOINT = _val
        break
_INSPEC_AVAILABLE = bool(_INSPEC_ENDPOINT)
_INSPEC_IMPORT_ERROR = None if _INSPEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inspec adapter"
)


_logger = logging.getLogger("oktimas.inspec")


def is_inspec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSPEC_AVAILABLE


def inspec_memory_add(text: str, namespace: str = "inspec") -> str:
    """Store a note in the OKTIMAS memory layer under the inspec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inspec_memory_search(query: str, namespace: str = "inspec", k: int = 3) -> list:
    """Search OKTIMAS memory for inspec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inspec_get_info() -> dict:
    """Return inspec integration info for discovery/registry."""
    return {
        "name": "inspec",
        "repo": "https://github.com/inspec/inspec",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSPEC_AVAILABLE,
        "load_error": _INSPEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inspec_available",
            "inspec_memory_add",
            "inspec_memory_search",
        ],
    }


__all__ = [
    "is_inspec_available",
    "inspec_memory_add",
    "inspec_memory_search",
    "inspec_get_info",
]

if _INSPEC_AVAILABLE:
    _logger.info("inspec adapter configured")
else:
    _logger.debug("inspec adapter not configured")
