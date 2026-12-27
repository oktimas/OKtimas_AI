"""gem/oq-engine integration for OKTIMAS.

gem/oq-engine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gem/oq-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEM_OQ_ENGINE_URL',)
_GEM_OQ_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEM_OQ_ENGINE_ENDPOINT = _val
        break
_GEM_OQ_ENGINE_AVAILABLE = bool(_GEM_OQ_ENGINE_ENDPOINT)
_GEM_OQ_ENGINE_IMPORT_ERROR = None if _GEM_OQ_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gem/oq-engine adapter"
)


_logger = logging.getLogger("oktimas.gem_oq_engine")


def is_gem_oq_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEM_OQ_ENGINE_AVAILABLE


def gem_oq_engine_memory_add(text: str, namespace: str = "gem_oq_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the gem/oq-engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gem_oq_engine_memory_search(query: str, namespace: str = "gem_oq_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for gem/oq-engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gem_oq_engine_get_info() -> dict:
    """Return gem/oq-engine integration info for discovery/registry."""
    return {
        "name": "gem/oq-engine",
        "repo": "https://github.com/gem/oq-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _GEM_OQ_ENGINE_AVAILABLE,
        "load_error": _GEM_OQ_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gem_oq_engine_available",
            "gem_oq_engine_memory_add",
            "gem_oq_engine_memory_search",
        ],
    }


__all__ = [
    "is_gem_oq_engine_available",
    "gem_oq_engine_memory_add",
    "gem_oq_engine_memory_search",
    "gem_oq_engine_get_info",
]

if _GEM_OQ_ENGINE_AVAILABLE:
    _logger.info("gem/oq-engine adapter configured")
else:
    _logger.debug("gem/oq-engine adapter not configured")
