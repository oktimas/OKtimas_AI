"""CodeBERT integration for OKTIMAS.

CodeBERT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/codebert

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEBERT_URL',)
_CODEBERT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEBERT_ENDPOINT = _val
        break
_CODEBERT_AVAILABLE = bool(_CODEBERT_ENDPOINT)
_CODEBERT_IMPORT_ERROR = None if _CODEBERT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CodeBERT adapter"
)


_logger = logging.getLogger("oktimas.codebert")


def is_codebert_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEBERT_AVAILABLE


def codebert_memory_add(text: str, namespace: str = "codebert") -> str:
    """Store a note in the OKTIMAS memory layer under the CodeBERT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codebert_memory_search(query: str, namespace: str = "codebert", k: int = 3) -> list:
    """Search OKTIMAS memory for CodeBERT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codebert_get_info() -> dict:
    """Return CodeBERT integration info for discovery/registry."""
    return {
        "name": "CodeBERT",
        "repo": "https://github.com/microsoft/codebert",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEBERT_AVAILABLE,
        "load_error": _CODEBERT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codebert_available",
            "codebert_memory_add",
            "codebert_memory_search",
        ],
    }


__all__ = [
    "is_codebert_available",
    "codebert_memory_add",
    "codebert_memory_search",
    "codebert_get_info",
]

if _CODEBERT_AVAILABLE:
    _logger.info("CodeBERT adapter configured")
else:
    _logger.debug("CodeBERT adapter not configured")
