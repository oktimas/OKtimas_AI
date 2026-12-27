"""Elixir integration for OKTIMAS.

Elixir (unverified) [529] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elixir-lang/elixir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ELIXIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELIXIR_ENDPOINT = _val
        break
_ELIXIR_AVAILABLE = bool(_ELIXIR_ENDPOINT)
_ELIXIR_IMPORT_ERROR = None if _ELIXIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Elixir adapter"
)


_logger = logging.getLogger("oktimas.elixir")


def is_elixir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELIXIR_AVAILABLE


def elixir_memory_add(text: str, namespace: str = "elixir") -> str:
    """Store a note in the OKTIMAS memory layer under the Elixir namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elixir_memory_search(query: str, namespace: str = "elixir", k: int = 3) -> list:
    """Search OKTIMAS memory for Elixir notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elixir_get_info() -> dict:
    """Return Elixir integration info for discovery/registry."""
    return {
        "name": "Elixir",
        "repo": "https://github.com/elixir-lang/elixir",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELIXIR_AVAILABLE,
        "load_error": _ELIXIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elixir_available",
            "elixir_memory_add",
            "elixir_memory_search",
        ],
    }


__all__ = [
    "is_elixir_available",
    "elixir_memory_add",
    "elixir_memory_search",
    "elixir_get_info",
]

if _ELIXIR_AVAILABLE:
    _logger.info("Elixir adapter configured")
else:
    _logger.debug("Elixir adapter not configured")
