"""injecagent integration for OKTIMAS.

injecagent (unverified) [1490] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uiuc-kang-lab/InjecAgent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INJECAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INJECAGENT_ENDPOINT = _val
        break
_INJECAGENT_AVAILABLE = bool(_INJECAGENT_ENDPOINT)
_INJECAGENT_IMPORT_ERROR = None if _INJECAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the injecagent adapter"
)


_logger = logging.getLogger("oktimas.injecagent")


def is_injecagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INJECAGENT_AVAILABLE


def injecagent_memory_add(text: str, namespace: str = "injecagent") -> str:
    """Store a note in the OKTIMAS memory layer under the injecagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def injecagent_memory_search(query: str, namespace: str = "injecagent", k: int = 3) -> list:
    """Search OKTIMAS memory for injecagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def injecagent_get_info() -> dict:
    """Return injecagent integration info for discovery/registry."""
    return {
        "name": "injecagent",
        "repo": "https://github.com/uiuc-kang-lab/InjecAgent",
        "license": "unverified",
        "kind": "adapter",
        "available": _INJECAGENT_AVAILABLE,
        "load_error": _INJECAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_injecagent_available",
            "injecagent_memory_add",
            "injecagent_memory_search",
        ],
    }


__all__ = [
    "is_injecagent_available",
    "injecagent_memory_add",
    "injecagent_memory_search",
    "injecagent_get_info",
]

if _INJECAGENT_AVAILABLE:
    _logger.info("injecagent adapter configured")
else:
    _logger.debug("injecagent adapter not configured")
