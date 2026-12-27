"""FinceptTerminal integration for OKTIMAS.

FinceptTerminal (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fincept-corporation/finceptterminal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FINCEPTTERMINAL_URL',)
_FINCEPTTERMINAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FINCEPTTERMINAL_ENDPOINT = _val
        break
_FINCEPTTERMINAL_AVAILABLE = bool(_FINCEPTTERMINAL_ENDPOINT)
_FINCEPTTERMINAL_IMPORT_ERROR = None if _FINCEPTTERMINAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FinceptTerminal adapter"
)


_logger = logging.getLogger("oktimas.finceptterminal")


def is_finceptterminal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FINCEPTTERMINAL_AVAILABLE


def finceptterminal_memory_add(text: str, namespace: str = "finceptterminal") -> str:
    """Store a note in the OKTIMAS memory layer under the FinceptTerminal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def finceptterminal_memory_search(query: str, namespace: str = "finceptterminal", k: int = 3) -> list:
    """Search OKTIMAS memory for FinceptTerminal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def finceptterminal_get_info() -> dict:
    """Return FinceptTerminal integration info for discovery/registry."""
    return {
        "name": "FinceptTerminal",
        "repo": "https://github.com/fincept-corporation/finceptterminal",
        "license": "unverified",
        "kind": "adapter",
        "available": _FINCEPTTERMINAL_AVAILABLE,
        "load_error": _FINCEPTTERMINAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_finceptterminal_available",
            "finceptterminal_memory_add",
            "finceptterminal_memory_search",
        ],
    }


__all__ = [
    "is_finceptterminal_available",
    "finceptterminal_memory_add",
    "finceptterminal_memory_search",
    "finceptterminal_get_info",
]

if _FINCEPTTERMINAL_AVAILABLE:
    _logger.info("FinceptTerminal adapter configured")
else:
    _logger.debug("FinceptTerminal adapter not configured")
