"""ProjeQtOr/projeqtor integration for OKTIMAS.

ProjeQtOr/projeqtor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ProjeQtOr/projeqtor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROJEQTOR_PROJEQTOR_URL',)
_PROJEQTOR_PROJEQTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJEQTOR_PROJEQTOR_ENDPOINT = _val
        break
_PROJEQTOR_PROJEQTOR_AVAILABLE = bool(_PROJEQTOR_PROJEQTOR_ENDPOINT)
_PROJEQTOR_PROJEQTOR_IMPORT_ERROR = None if _PROJEQTOR_PROJEQTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ProjeQtOr/projeqtor adapter"
)


_logger = logging.getLogger("oktimas.projeqtor_projeqtor")


def is_projeqtor_projeqtor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJEQTOR_PROJEQTOR_AVAILABLE


def projeqtor_projeqtor_memory_add(text: str, namespace: str = "projeqtor_projeqtor") -> str:
    """Store a note in the OKTIMAS memory layer under the ProjeQtOr/projeqtor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def projeqtor_projeqtor_memory_search(query: str, namespace: str = "projeqtor_projeqtor", k: int = 3) -> list:
    """Search OKTIMAS memory for ProjeQtOr/projeqtor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def projeqtor_projeqtor_get_info() -> dict:
    """Return ProjeQtOr/projeqtor integration info for discovery/registry."""
    return {
        "name": "ProjeQtOr/projeqtor",
        "repo": "https://github.com/ProjeQtOr/projeqtor",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJEQTOR_PROJEQTOR_AVAILABLE,
        "load_error": _PROJEQTOR_PROJEQTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_projeqtor_projeqtor_available",
            "projeqtor_projeqtor_memory_add",
            "projeqtor_projeqtor_memory_search",
        ],
    }


__all__ = [
    "is_projeqtor_projeqtor_available",
    "projeqtor_projeqtor_memory_add",
    "projeqtor_projeqtor_memory_search",
    "projeqtor_projeqtor_get_info",
]

if _PROJEQTOR_PROJEQTOR_AVAILABLE:
    _logger.info("ProjeQtOr/projeqtor adapter configured")
else:
    _logger.debug("ProjeQtOr/projeqtor adapter not configured")
