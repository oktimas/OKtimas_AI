"""Bert-VITS2 integration for OKTIMAS.

Bert-VITS2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fishaudio/bert-vits2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BERT_VITS2_URL',)
_BERT_VITS2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BERT_VITS2_ENDPOINT = _val
        break
_BERT_VITS2_AVAILABLE = bool(_BERT_VITS2_ENDPOINT)
_BERT_VITS2_IMPORT_ERROR = None if _BERT_VITS2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bert-VITS2 adapter"
)


_logger = logging.getLogger("oktimas.bert_vits2")


def is_bert_vits2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BERT_VITS2_AVAILABLE


def bert_vits2_memory_add(text: str, namespace: str = "bert_vits2") -> str:
    """Store a note in the OKTIMAS memory layer under the Bert-VITS2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bert_vits2_memory_search(query: str, namespace: str = "bert_vits2", k: int = 3) -> list:
    """Search OKTIMAS memory for Bert-VITS2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bert_vits2_get_info() -> dict:
    """Return Bert-VITS2 integration info for discovery/registry."""
    return {
        "name": "Bert-VITS2",
        "repo": "https://github.com/fishaudio/bert-vits2",
        "license": "unverified",
        "kind": "adapter",
        "available": _BERT_VITS2_AVAILABLE,
        "load_error": _BERT_VITS2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bert_vits2_available",
            "bert_vits2_memory_add",
            "bert_vits2_memory_search",
        ],
    }


__all__ = [
    "is_bert_vits2_available",
    "bert_vits2_memory_add",
    "bert_vits2_memory_search",
    "bert_vits2_get_info",
]

if _BERT_VITS2_AVAILABLE:
    _logger.info("Bert-VITS2 adapter configured")
else:
    _logger.debug("Bert-VITS2 adapter not configured")
