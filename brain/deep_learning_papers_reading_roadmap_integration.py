"""Deep-Learning-Papers-Reading-Roadmap integration for OKTIMAS.

Deep-Learning-Papers-Reading-Roadmap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/floodsung/Deep-Learning-Papers-Reading-Roadmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEP_LEARNING_PAPERS_READING_ROADMAP_URL',)
_DEEP_LEARNING_PAPERS_READING_ROADMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEP_LEARNING_PAPERS_READING_ROADMAP_ENDPOINT = _val
        break
_DEEP_LEARNING_PAPERS_READING_ROADMAP_AVAILABLE = bool(_DEEP_LEARNING_PAPERS_READING_ROADMAP_ENDPOINT)
_DEEP_LEARNING_PAPERS_READING_ROADMAP_IMPORT_ERROR = None if _DEEP_LEARNING_PAPERS_READING_ROADMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deep-Learning-Papers-Reading-Roadmap adapter"
)


_logger = logging.getLogger("oktimas.deep_learning_papers_reading_roadmap")


def is_deep_learning_papers_reading_roadmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEP_LEARNING_PAPERS_READING_ROADMAP_AVAILABLE


def deep_learning_papers_reading_roadmap_memory_add(text: str, namespace: str = "deep_learning_papers_reading_roadmap") -> str:
    """Store a note in the OKTIMAS memory layer under the Deep-Learning-Papers-Reading-Roadmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deep_learning_papers_reading_roadmap_memory_search(query: str, namespace: str = "deep_learning_papers_reading_roadmap", k: int = 3) -> list:
    """Search OKTIMAS memory for Deep-Learning-Papers-Reading-Roadmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deep_learning_papers_reading_roadmap_get_info() -> dict:
    """Return Deep-Learning-Papers-Reading-Roadmap integration info for discovery/registry."""
    return {
        "name": "Deep-Learning-Papers-Reading-Roadmap",
        "repo": "https://github.com/floodsung/Deep-Learning-Papers-Reading-Roadmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEP_LEARNING_PAPERS_READING_ROADMAP_AVAILABLE,
        "load_error": _DEEP_LEARNING_PAPERS_READING_ROADMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deep_learning_papers_reading_roadmap_available",
            "deep_learning_papers_reading_roadmap_memory_add",
            "deep_learning_papers_reading_roadmap_memory_search",
        ],
    }


__all__ = [
    "is_deep_learning_papers_reading_roadmap_available",
    "deep_learning_papers_reading_roadmap_memory_add",
    "deep_learning_papers_reading_roadmap_memory_search",
    "deep_learning_papers_reading_roadmap_get_info",
]

if _DEEP_LEARNING_PAPERS_READING_ROADMAP_AVAILABLE:
    _logger.info("Deep-Learning-Papers-Reading-Roadmap adapter configured")
else:
    _logger.debug("Deep-Learning-Papers-Reading-Roadmap adapter not configured")
