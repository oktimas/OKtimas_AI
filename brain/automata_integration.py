"""automata integration for OKTIMAS.

automata (Apache-2.0) [25] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/emrgnt-cmplxty/automata

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMATA_URL',)
_AUTOMATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMATA_ENDPOINT = _val
        break
_AUTOMATA_AVAILABLE = bool(_AUTOMATA_ENDPOINT)
_AUTOMATA_IMPORT_ERROR = None if _AUTOMATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the automata adapter"
)


_logger = logging.getLogger("oktimas.automata")


def is_automata_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMATA_AVAILABLE


def automata_memory_add(text: str, namespace: str = "automata") -> str:
    """Store a note in the OKTIMAS memory layer under the automata namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automata_memory_search(query: str, namespace: str = "automata", k: int = 3) -> list:
    """Search OKTIMAS memory for automata notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automata_get_info() -> dict:
    """Return automata integration info for discovery/registry."""
    return {
        "name": "automata",
        "repo": "https://github.com/emrgnt-cmplxty/automata",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AUTOMATA_AVAILABLE,
        "load_error": _AUTOMATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automata_available",
            "automata_memory_add",
            "automata_memory_search",
        ],
    }


__all__ = [
    "is_automata_available",
    "automata_memory_add",
    "automata_memory_search",
    "automata_get_info",
]

if _AUTOMATA_AVAILABLE:
    _logger.info("automata adapter configured")
else:
    _logger.debug("automata adapter not configured")
