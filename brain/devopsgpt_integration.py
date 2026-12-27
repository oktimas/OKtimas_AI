"""DevOpsGPT integration for OKTIMAS.

DevOpsGPT (NOASSERTION) [46] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kuafuai/DevOpsGPT

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEVOPSGPT_URL',)
_DEVOPSGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVOPSGPT_ENDPOINT = _val
        break
_DEVOPSGPT_AVAILABLE = bool(_DEVOPSGPT_ENDPOINT)
_DEVOPSGPT_IMPORT_ERROR = None if _DEVOPSGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DevOpsGPT adapter"
)


_logger = logging.getLogger("oktimas.devopsgpt")


def is_devopsgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVOPSGPT_AVAILABLE


def devopsgpt_memory_add(text: str, namespace: str = "devopsgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the DevOpsGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def devopsgpt_memory_search(query: str, namespace: str = "devopsgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for DevOpsGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def devopsgpt_get_info() -> dict:
    """Return DevOpsGPT integration info for discovery/registry."""
    return {
        "name": "DevOpsGPT",
        "repo": "https://github.com/kuafuai/DevOpsGPT",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _DEVOPSGPT_AVAILABLE,
        "load_error": _DEVOPSGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_devopsgpt_available",
            "devopsgpt_memory_add",
            "devopsgpt_memory_search",
        ],
    }


__all__ = [
    "is_devopsgpt_available",
    "devopsgpt_memory_add",
    "devopsgpt_memory_search",
    "devopsgpt_get_info",
]

if _DEVOPSGPT_AVAILABLE:
    _logger.info("DevOpsGPT adapter configured")
else:
    _logger.debug("DevOpsGPT adapter not configured")
