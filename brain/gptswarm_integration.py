"""GPTSwarm integration for OKTIMAS.

GPTSwarm (MIT) [53] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metauto-ai/GPTSwarm

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPTSWARM_URL',)
_GPTSWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPTSWARM_ENDPOINT = _val
        break
_GPTSWARM_AVAILABLE = bool(_GPTSWARM_ENDPOINT)
_GPTSWARM_IMPORT_ERROR = None if _GPTSWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPTSwarm adapter"
)


_logger = logging.getLogger("oktimas.gptswarm")


def is_gptswarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPTSWARM_AVAILABLE


def gptswarm_memory_add(text: str, namespace: str = "gptswarm") -> str:
    """Store a note in the OKTIMAS memory layer under the GPTSwarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptswarm_memory_search(query: str, namespace: str = "gptswarm", k: int = 3) -> list:
    """Search OKTIMAS memory for GPTSwarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptswarm_get_info() -> dict:
    """Return GPTSwarm integration info for discovery/registry."""
    return {
        "name": "GPTSwarm",
        "repo": "https://github.com/metauto-ai/GPTSwarm",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPTSWARM_AVAILABLE,
        "load_error": _GPTSWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gptswarm_available",
            "gptswarm_memory_add",
            "gptswarm_memory_search",
        ],
    }


__all__ = [
    "is_gptswarm_available",
    "gptswarm_memory_add",
    "gptswarm_memory_search",
    "gptswarm_get_info",
]

if _GPTSWARM_AVAILABLE:
    _logger.info("GPTSwarm adapter configured")
else:
    _logger.debug("GPTSwarm adapter not configured")
