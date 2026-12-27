"""dsh-superagent-prototype integration for OKTIMAS.

dsh-superagent-prototype (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/dsh-superagent-prototype

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSH_SUPERAGENT_PROTOTYPE_URL',)
_DSH_SUPERAGENT_PROTOTYPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSH_SUPERAGENT_PROTOTYPE_ENDPOINT = _val
        break
_DSH_SUPERAGENT_PROTOTYPE_AVAILABLE = bool(_DSH_SUPERAGENT_PROTOTYPE_ENDPOINT)
_DSH_SUPERAGENT_PROTOTYPE_IMPORT_ERROR = None if _DSH_SUPERAGENT_PROTOTYPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dsh-superagent-prototype adapter"
)


_logger = logging.getLogger("oktimas.dsh_superagent_prototype")


def is_dsh_superagent_prototype_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSH_SUPERAGENT_PROTOTYPE_AVAILABLE


def dsh_superagent_prototype_memory_add(text: str, namespace: str = "dsh_superagent_prototype") -> str:
    """Store a note in the OKTIMAS memory layer under the dsh-superagent-prototype namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsh_superagent_prototype_memory_search(query: str, namespace: str = "dsh_superagent_prototype", k: int = 3) -> list:
    """Search OKTIMAS memory for dsh-superagent-prototype notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsh_superagent_prototype_get_info() -> dict:
    """Return dsh-superagent-prototype integration info for discovery/registry."""
    return {
        "name": "dsh-superagent-prototype",
        "repo": "https://github.com/deepseek-ai/dsh-superagent-prototype",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSH_SUPERAGENT_PROTOTYPE_AVAILABLE,
        "load_error": _DSH_SUPERAGENT_PROTOTYPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsh_superagent_prototype_available",
            "dsh_superagent_prototype_memory_add",
            "dsh_superagent_prototype_memory_search",
        ],
    }


__all__ = [
    "is_dsh_superagent_prototype_available",
    "dsh_superagent_prototype_memory_add",
    "dsh_superagent_prototype_memory_search",
    "dsh_superagent_prototype_get_info",
]

if _DSH_SUPERAGENT_PROTOTYPE_AVAILABLE:
    _logger.info("dsh-superagent-prototype adapter configured")
else:
    _logger.debug("dsh-superagent-prototype adapter not configured")
