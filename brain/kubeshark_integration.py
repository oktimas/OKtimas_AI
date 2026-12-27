"""kubeshark integration for OKTIMAS.

kubeshark (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubeshark/kubeshark

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBESHARK_URL',)
_KUBESHARK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBESHARK_ENDPOINT = _val
        break
_KUBESHARK_AVAILABLE = bool(_KUBESHARK_ENDPOINT)
_KUBESHARK_IMPORT_ERROR = None if _KUBESHARK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kubeshark adapter"
)


_logger = logging.getLogger("oktimas.kubeshark")


def is_kubeshark_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBESHARK_AVAILABLE


def kubeshark_memory_add(text: str, namespace: str = "kubeshark") -> str:
    """Store a note in the OKTIMAS memory layer under the kubeshark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubeshark_memory_search(query: str, namespace: str = "kubeshark", k: int = 3) -> list:
    """Search OKTIMAS memory for kubeshark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubeshark_get_info() -> dict:
    """Return kubeshark integration info for discovery/registry."""
    return {
        "name": "kubeshark",
        "repo": "https://github.com/kubeshark/kubeshark",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBESHARK_AVAILABLE,
        "load_error": _KUBESHARK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubeshark_available",
            "kubeshark_memory_add",
            "kubeshark_memory_search",
        ],
    }


__all__ = [
    "is_kubeshark_available",
    "kubeshark_memory_add",
    "kubeshark_memory_search",
    "kubeshark_get_info",
]

if _KUBESHARK_AVAILABLE:
    _logger.info("kubeshark adapter configured")
else:
    _logger.debug("kubeshark adapter not configured")
