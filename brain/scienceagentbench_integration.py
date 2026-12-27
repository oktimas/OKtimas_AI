"""ScienceAgentBench integration for OKTIMAS.

ScienceAgentBench (Apache-2.0) [B211] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OSU-NLP-Group/ScienceAgentBench

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCIENCEAGENTBENCH_DIR',)
_SCIENCEAGENTBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCIENCEAGENTBENCH_ENDPOINT = _val
        break
_SCIENCEAGENTBENCH_AVAILABLE = bool(_SCIENCEAGENTBENCH_ENDPOINT)
_SCIENCEAGENTBENCH_IMPORT_ERROR = None if _SCIENCEAGENTBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ScienceAgentBench adapter"
)


_logger = logging.getLogger("oktimas.scienceagentbench")


def is_scienceagentbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCIENCEAGENTBENCH_AVAILABLE


def scienceagentbench_memory_add(text: str, namespace: str = "scienceagentbench") -> str:
    """Store a note in the OKTIMAS memory layer under the ScienceAgentBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scienceagentbench_memory_search(query: str, namespace: str = "scienceagentbench", k: int = 3) -> list:
    """Search OKTIMAS memory for ScienceAgentBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scienceagentbench_get_info() -> dict:
    """Return ScienceAgentBench integration info for discovery/registry."""
    return {
        "name": "ScienceAgentBench",
        "repo": "https://github.com/OSU-NLP-Group/ScienceAgentBench",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SCIENCEAGENTBENCH_AVAILABLE,
        "load_error": _SCIENCEAGENTBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scienceagentbench_available",
            "scienceagentbench_memory_add",
            "scienceagentbench_memory_search",
        ],
    }


__all__ = [
    "is_scienceagentbench_available",
    "scienceagentbench_memory_add",
    "scienceagentbench_memory_search",
    "scienceagentbench_get_info",
]

if _SCIENCEAGENTBENCH_AVAILABLE:
    _logger.info("ScienceAgentBench adapter configured")
else:
    _logger.debug("ScienceAgentBench adapter not configured")
