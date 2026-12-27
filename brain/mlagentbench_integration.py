"""MLAgentBench integration for OKTIMAS.

MLAgentBench (MIT) [B212] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snap-stanford/MLAgentBench

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLAGENTBENCH_DIR',)
_MLAGENTBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLAGENTBENCH_ENDPOINT = _val
        break
_MLAGENTBENCH_AVAILABLE = bool(_MLAGENTBENCH_ENDPOINT)
_MLAGENTBENCH_IMPORT_ERROR = None if _MLAGENTBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MLAgentBench adapter"
)


_logger = logging.getLogger("oktimas.mlagentbench")


def is_mlagentbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLAGENTBENCH_AVAILABLE


def mlagentbench_memory_add(text: str, namespace: str = "mlagentbench") -> str:
    """Store a note in the OKTIMAS memory layer under the MLAgentBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlagentbench_memory_search(query: str, namespace: str = "mlagentbench", k: int = 3) -> list:
    """Search OKTIMAS memory for MLAgentBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlagentbench_get_info() -> dict:
    """Return MLAgentBench integration info for discovery/registry."""
    return {
        "name": "MLAgentBench",
        "repo": "https://github.com/snap-stanford/MLAgentBench",
        "license": "MIT",
        "kind": "adapter",
        "available": _MLAGENTBENCH_AVAILABLE,
        "load_error": _MLAGENTBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlagentbench_available",
            "mlagentbench_memory_add",
            "mlagentbench_memory_search",
        ],
    }


__all__ = [
    "is_mlagentbench_available",
    "mlagentbench_memory_add",
    "mlagentbench_memory_search",
    "mlagentbench_get_info",
]

if _MLAGENTBENCH_AVAILABLE:
    _logger.info("MLAgentBench adapter configured")
else:
    _logger.debug("MLAgentBench adapter not configured")
