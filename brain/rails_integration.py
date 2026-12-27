"""Rails integration for OKTIMAS.

Rails (unverified) [510] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rails/rails

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RAILS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAILS_ENDPOINT = _val
        break
_RAILS_AVAILABLE = bool(_RAILS_ENDPOINT)
_RAILS_IMPORT_ERROR = None if _RAILS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rails adapter"
)


_logger = logging.getLogger("oktimas.rails")


def is_rails_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAILS_AVAILABLE


def rails_memory_add(text: str, namespace: str = "rails") -> str:
    """Store a note in the OKTIMAS memory layer under the Rails namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rails_memory_search(query: str, namespace: str = "rails", k: int = 3) -> list:
    """Search OKTIMAS memory for Rails notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rails_get_info() -> dict:
    """Return Rails integration info for discovery/registry."""
    return {
        "name": "Rails",
        "repo": "https://github.com/rails/rails",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAILS_AVAILABLE,
        "load_error": _RAILS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rails_available",
            "rails_memory_add",
            "rails_memory_search",
        ],
    }


__all__ = [
    "is_rails_available",
    "rails_memory_add",
    "rails_memory_search",
    "rails_get_info",
]

if _RAILS_AVAILABLE:
    _logger.info("Rails adapter configured")
else:
    _logger.debug("Rails adapter not configured")
