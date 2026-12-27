"""Open Interpreter 01 integration for OKTIMAS.

Open Interpreter 01 (AGPL-3.0) [B96] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenInterpreter/01

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_INTERPRETER_01_DIR',)
_OPEN_INTERPRETER_01_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_INTERPRETER_01_ENDPOINT = _val
        break
_OPEN_INTERPRETER_01_AVAILABLE = bool(_OPEN_INTERPRETER_01_ENDPOINT)
_OPEN_INTERPRETER_01_IMPORT_ERROR = None if _OPEN_INTERPRETER_01_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Interpreter 01 adapter"
)


_logger = logging.getLogger("oktimas.open_interpreter_01")


def is_open_interpreter_01_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_INTERPRETER_01_AVAILABLE


def open_interpreter_01_memory_add(text: str, namespace: str = "open_interpreter_01") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Interpreter 01 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_interpreter_01_memory_search(query: str, namespace: str = "open_interpreter_01", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Interpreter 01 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_interpreter_01_get_info() -> dict:
    """Return Open Interpreter 01 integration info for discovery/registry."""
    return {
        "name": "Open Interpreter 01",
        "repo": "https://github.com/OpenInterpreter/01",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _OPEN_INTERPRETER_01_AVAILABLE,
        "load_error": _OPEN_INTERPRETER_01_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_interpreter_01_available",
            "open_interpreter_01_memory_add",
            "open_interpreter_01_memory_search",
        ],
    }


__all__ = [
    "is_open_interpreter_01_available",
    "open_interpreter_01_memory_add",
    "open_interpreter_01_memory_search",
    "open_interpreter_01_get_info",
]

if _OPEN_INTERPRETER_01_AVAILABLE:
    _logger.info("Open Interpreter 01 adapter configured")
else:
    _logger.debug("Open Interpreter 01 adapter not configured")
