"""awesome-deep-learning-papers integration for OKTIMAS.

awesome-deep-learning-papers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/terryum/awesome-deep-learning-papers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_DEEP_LEARNING_PAPERS_URL',)
_AWESOME_DEEP_LEARNING_PAPERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_DEEP_LEARNING_PAPERS_ENDPOINT = _val
        break
_AWESOME_DEEP_LEARNING_PAPERS_AVAILABLE = bool(_AWESOME_DEEP_LEARNING_PAPERS_ENDPOINT)
_AWESOME_DEEP_LEARNING_PAPERS_IMPORT_ERROR = None if _AWESOME_DEEP_LEARNING_PAPERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-deep-learning-papers adapter"
)


_logger = logging.getLogger("oktimas.awesome_deep_learning_papers")


def is_awesome_deep_learning_papers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_DEEP_LEARNING_PAPERS_AVAILABLE


def awesome_deep_learning_papers_memory_add(text: str, namespace: str = "awesome_deep_learning_papers") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-deep-learning-papers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_deep_learning_papers_memory_search(query: str, namespace: str = "awesome_deep_learning_papers", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-deep-learning-papers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_deep_learning_papers_get_info() -> dict:
    """Return awesome-deep-learning-papers integration info for discovery/registry."""
    return {
        "name": "awesome-deep-learning-papers",
        "repo": "https://github.com/terryum/awesome-deep-learning-papers",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_DEEP_LEARNING_PAPERS_AVAILABLE,
        "load_error": _AWESOME_DEEP_LEARNING_PAPERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_deep_learning_papers_available",
            "awesome_deep_learning_papers_memory_add",
            "awesome_deep_learning_papers_memory_search",
        ],
    }


__all__ = [
    "is_awesome_deep_learning_papers_available",
    "awesome_deep_learning_papers_memory_add",
    "awesome_deep_learning_papers_memory_search",
    "awesome_deep_learning_papers_get_info",
]

if _AWESOME_DEEP_LEARNING_PAPERS_AVAILABLE:
    _logger.info("awesome-deep-learning-papers adapter configured")
else:
    _logger.debug("awesome-deep-learning-papers adapter not configured")
