"""breferrari/obsidian-mind integration for OKTIMAS.

breferrari/obsidian-mind (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/breferrari/obsidian-mind

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BREFERRARI_OBSIDIAN_MIND_URL',)
_BREFERRARI_OBSIDIAN_MIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BREFERRARI_OBSIDIAN_MIND_ENDPOINT = _val
        break
_BREFERRARI_OBSIDIAN_MIND_AVAILABLE = bool(_BREFERRARI_OBSIDIAN_MIND_ENDPOINT)
_BREFERRARI_OBSIDIAN_MIND_IMPORT_ERROR = None if _BREFERRARI_OBSIDIAN_MIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the breferrari/obsidian-mind adapter"
)


_logger = logging.getLogger("oktimas.breferrari_obsidian_mind")


def is_breferrari_obsidian_mind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BREFERRARI_OBSIDIAN_MIND_AVAILABLE


def breferrari_obsidian_mind_memory_add(text: str, namespace: str = "breferrari_obsidian_mind") -> str:
    """Store a note in the OKTIMAS memory layer under the breferrari/obsidian-mind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def breferrari_obsidian_mind_memory_search(query: str, namespace: str = "breferrari_obsidian_mind", k: int = 3) -> list:
    """Search OKTIMAS memory for breferrari/obsidian-mind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def breferrari_obsidian_mind_get_info() -> dict:
    """Return breferrari/obsidian-mind integration info for discovery/registry."""
    return {
        "name": "breferrari/obsidian-mind",
        "repo": "https://github.com/breferrari/obsidian-mind",
        "license": "unverified",
        "kind": "adapter",
        "available": _BREFERRARI_OBSIDIAN_MIND_AVAILABLE,
        "load_error": _BREFERRARI_OBSIDIAN_MIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_breferrari_obsidian_mind_available",
            "breferrari_obsidian_mind_memory_add",
            "breferrari_obsidian_mind_memory_search",
        ],
    }


__all__ = [
    "is_breferrari_obsidian_mind_available",
    "breferrari_obsidian_mind_memory_add",
    "breferrari_obsidian_mind_memory_search",
    "breferrari_obsidian_mind_get_info",
]

if _BREFERRARI_OBSIDIAN_MIND_AVAILABLE:
    _logger.info("breferrari/obsidian-mind adapter configured")
else:
    _logger.debug("breferrari/obsidian-mind adapter not configured")
