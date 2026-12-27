"""MCTS-Reasoning integration for OKTIMAS.

MCTS-Reasoning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/queelius/mcts-reasoning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCTS_REASONING_URL',)
_MCTS_REASONING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCTS_REASONING_ENDPOINT = _val
        break
_MCTS_REASONING_AVAILABLE = bool(_MCTS_REASONING_ENDPOINT)
_MCTS_REASONING_IMPORT_ERROR = None if _MCTS_REASONING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCTS-Reasoning adapter"
)


_logger = logging.getLogger("oktimas.mcts_reasoning")


def is_mcts_reasoning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCTS_REASONING_AVAILABLE


def mcts_reasoning_memory_add(text: str, namespace: str = "mcts_reasoning") -> str:
    """Store a note in the OKTIMAS memory layer under the MCTS-Reasoning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcts_reasoning_memory_search(query: str, namespace: str = "mcts_reasoning", k: int = 3) -> list:
    """Search OKTIMAS memory for MCTS-Reasoning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcts_reasoning_get_info() -> dict:
    """Return MCTS-Reasoning integration info for discovery/registry."""
    return {
        "name": "MCTS-Reasoning",
        "repo": "https://github.com/queelius/mcts-reasoning",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCTS_REASONING_AVAILABLE,
        "load_error": _MCTS_REASONING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcts_reasoning_available",
            "mcts_reasoning_memory_add",
            "mcts_reasoning_memory_search",
        ],
    }


__all__ = [
    "is_mcts_reasoning_available",
    "mcts_reasoning_memory_add",
    "mcts_reasoning_memory_search",
    "mcts_reasoning_get_info",
]

if _MCTS_REASONING_AVAILABLE:
    _logger.info("MCTS-Reasoning adapter configured")
else:
    _logger.debug("MCTS-Reasoning adapter not configured")
