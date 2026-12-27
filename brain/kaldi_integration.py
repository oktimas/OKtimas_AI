"""Kaldi integration for OKTIMAS.

Kaldi (unverified) [214] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kaldi-asr/kaldi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KALDI_URL',)
_KALDI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KALDI_ENDPOINT = _val
        break
_KALDI_AVAILABLE = bool(_KALDI_ENDPOINT)
_KALDI_IMPORT_ERROR = None if _KALDI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kaldi adapter"
)


_logger = logging.getLogger("oktimas.kaldi")


def is_kaldi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KALDI_AVAILABLE


def kaldi_memory_add(text: str, namespace: str = "kaldi") -> str:
    """Store a note in the OKTIMAS memory layer under the Kaldi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kaldi_memory_search(query: str, namespace: str = "kaldi", k: int = 3) -> list:
    """Search OKTIMAS memory for Kaldi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kaldi_get_info() -> dict:
    """Return Kaldi integration info for discovery/registry."""
    return {
        "name": "Kaldi",
        "repo": "https://github.com/kaldi-asr/kaldi",
        "license": "unverified",
        "kind": "adapter",
        "available": _KALDI_AVAILABLE,
        "load_error": _KALDI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kaldi_available",
            "kaldi_memory_add",
            "kaldi_memory_search",
        ],
    }


__all__ = [
    "is_kaldi_available",
    "kaldi_memory_add",
    "kaldi_memory_search",
    "kaldi_get_info",
]

if _KALDI_AVAILABLE:
    _logger.info("Kaldi adapter configured")
else:
    _logger.debug("Kaldi adapter not configured")
