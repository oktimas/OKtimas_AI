"""paper-orchestra integration for OKTIMAS.

paper-orchestra (Apache-2.0) [60] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research/paper-orchestra

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAPER_ORCHESTRA_URL',)
_PAPER_ORCHESTRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPER_ORCHESTRA_ENDPOINT = _val
        break
_PAPER_ORCHESTRA_AVAILABLE = bool(_PAPER_ORCHESTRA_ENDPOINT)
_PAPER_ORCHESTRA_IMPORT_ERROR = None if _PAPER_ORCHESTRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the paper-orchestra adapter"
)


_logger = logging.getLogger("oktimas.paper_orchestra")


def is_paper_orchestra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPER_ORCHESTRA_AVAILABLE


def paper_orchestra_memory_add(text: str, namespace: str = "paper_orchestra") -> str:
    """Store a note in the OKTIMAS memory layer under the paper-orchestra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paper_orchestra_memory_search(query: str, namespace: str = "paper_orchestra", k: int = 3) -> list:
    """Search OKTIMAS memory for paper-orchestra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paper_orchestra_get_info() -> dict:
    """Return paper-orchestra integration info for discovery/registry."""
    return {
        "name": "paper-orchestra",
        "repo": "https://github.com/google-research/paper-orchestra",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PAPER_ORCHESTRA_AVAILABLE,
        "load_error": _PAPER_ORCHESTRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paper_orchestra_available",
            "paper_orchestra_memory_add",
            "paper_orchestra_memory_search",
        ],
    }


__all__ = [
    "is_paper_orchestra_available",
    "paper_orchestra_memory_add",
    "paper_orchestra_memory_search",
    "paper_orchestra_get_info",
]

if _PAPER_ORCHESTRA_AVAILABLE:
    _logger.info("paper-orchestra adapter configured")
else:
    _logger.debug("paper-orchestra adapter not configured")
