"""E2B Code Interpreter integration for OKTIMAS.

E2B Code Interpreter (unverified) [375] — optional Python package bridge with OKTIMAS memory.
https://github.com/e2b-dev/code-interpreter

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_E2B_CODE_INTERPRETER_AVAILABLE = False
_E2B_CODE_INTERPRETER_IMPORT_ERROR = None
try:
    import e2b_code_interpreter  # type: ignore
    _E2B_CODE_INTERPRETER_AVAILABLE = True
    _E2B_CODE_INTERPRETER_IMPORT_ERROR = None
except BaseException as exc:
    _E2B_CODE_INTERPRETER_AVAILABLE = False
    _E2B_CODE_INTERPRETER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.e2b_code_interpreter")
_ENV_REQUIRED = ('E2B_CODE_INTERPRETER_URL',)


def is_e2b_code_interpreter_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _E2B_CODE_INTERPRETER_AVAILABLE


def e2b_code_interpreter_memory_add(text: str, namespace: str = "e2b_code_interpreter") -> str:
    """Store a note in the OKTIMAS memory layer under the E2B Code Interpreter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e2b_code_interpreter_memory_search(query: str, namespace: str = "e2b_code_interpreter", k: int = 3) -> list:
    """Search OKTIMAS memory for E2B Code Interpreter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e2b_code_interpreter_get_info() -> dict:
    """Return E2B Code Interpreter integration info for discovery/registry."""
    info = {
        "name": "E2B Code Interpreter",
        "repo": "https://github.com/e2b-dev/code-interpreter",
        "license": "unverified",
        "package": "e2b-code-interpreter",
        "available": _E2B_CODE_INTERPRETER_AVAILABLE,
        "load_error": _E2B_CODE_INTERPRETER_IMPORT_ERROR,
        "capabilities": [
            "is_e2b_code_interpreter_available",
            "e2b_code_interpreter_memory_add",
            "e2b_code_interpreter_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_e2b_code_interpreter_available",
    "e2b_code_interpreter_memory_add",
    "e2b_code_interpreter_memory_search",
    "e2b_code_interpreter_get_info",
]

if _E2B_CODE_INTERPRETER_AVAILABLE:
    _logger.info("E2B Code Interpreter integration loaded")
else:
    _logger.debug("E2B Code Interpreter not available - no-op bridge")
