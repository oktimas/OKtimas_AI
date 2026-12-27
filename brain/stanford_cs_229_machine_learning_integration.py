"""stanford-cs-229-machine-learning integration for OKTIMAS.

stanford-cs-229-machine-learning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/afshinea/stanford-cs-229-machine-learning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STANFORD_CS_229_MACHINE_LEARNING_URL',)
_STANFORD_CS_229_MACHINE_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STANFORD_CS_229_MACHINE_LEARNING_ENDPOINT = _val
        break
_STANFORD_CS_229_MACHINE_LEARNING_AVAILABLE = bool(_STANFORD_CS_229_MACHINE_LEARNING_ENDPOINT)
_STANFORD_CS_229_MACHINE_LEARNING_IMPORT_ERROR = None if _STANFORD_CS_229_MACHINE_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stanford-cs-229-machine-learning adapter"
)


_logger = logging.getLogger("oktimas.stanford_cs_229_machine_learning")


def is_stanford_cs_229_machine_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STANFORD_CS_229_MACHINE_LEARNING_AVAILABLE


def stanford_cs_229_machine_learning_memory_add(text: str, namespace: str = "stanford_cs_229_machine_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the stanford-cs-229-machine-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stanford_cs_229_machine_learning_memory_search(query: str, namespace: str = "stanford_cs_229_machine_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for stanford-cs-229-machine-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stanford_cs_229_machine_learning_get_info() -> dict:
    """Return stanford-cs-229-machine-learning integration info for discovery/registry."""
    return {
        "name": "stanford-cs-229-machine-learning",
        "repo": "https://github.com/afshinea/stanford-cs-229-machine-learning",
        "license": "unverified",
        "kind": "adapter",
        "available": _STANFORD_CS_229_MACHINE_LEARNING_AVAILABLE,
        "load_error": _STANFORD_CS_229_MACHINE_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stanford_cs_229_machine_learning_available",
            "stanford_cs_229_machine_learning_memory_add",
            "stanford_cs_229_machine_learning_memory_search",
        ],
    }


__all__ = [
    "is_stanford_cs_229_machine_learning_available",
    "stanford_cs_229_machine_learning_memory_add",
    "stanford_cs_229_machine_learning_memory_search",
    "stanford_cs_229_machine_learning_get_info",
]

if _STANFORD_CS_229_MACHINE_LEARNING_AVAILABLE:
    _logger.info("stanford-cs-229-machine-learning adapter configured")
else:
    _logger.debug("stanford-cs-229-machine-learning adapter not configured")
