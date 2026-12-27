"""codeinterpreter-api integration for OKTIMAS.

codeinterpreter-api (MIT) [93] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shroominic/codeinterpreter-api

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEINTERPRETER_API_URL',)
_CODEINTERPRETER_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEINTERPRETER_API_ENDPOINT = _val
        break
_CODEINTERPRETER_API_AVAILABLE = bool(_CODEINTERPRETER_API_ENDPOINT)
_CODEINTERPRETER_API_IMPORT_ERROR = None if _CODEINTERPRETER_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codeinterpreter-api adapter"
)


_logger = logging.getLogger("oktimas.codeinterpreter_api")


def is_codeinterpreter_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEINTERPRETER_API_AVAILABLE


def codeinterpreter_api_memory_add(text: str, namespace: str = "codeinterpreter_api") -> str:
    """Store a note in the OKTIMAS memory layer under the codeinterpreter-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codeinterpreter_api_memory_search(query: str, namespace: str = "codeinterpreter_api", k: int = 3) -> list:
    """Search OKTIMAS memory for codeinterpreter-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codeinterpreter_api_get_info() -> dict:
    """Return codeinterpreter-api integration info for discovery/registry."""
    return {
        "name": "codeinterpreter-api",
        "repo": "https://github.com/shroominic/codeinterpreter-api",
        "license": "MIT",
        "kind": "adapter",
        "available": _CODEINTERPRETER_API_AVAILABLE,
        "load_error": _CODEINTERPRETER_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codeinterpreter_api_available",
            "codeinterpreter_api_memory_add",
            "codeinterpreter_api_memory_search",
        ],
    }


__all__ = [
    "is_codeinterpreter_api_available",
    "codeinterpreter_api_memory_add",
    "codeinterpreter_api_memory_search",
    "codeinterpreter_api_get_info",
]

if _CODEINTERPRETER_API_AVAILABLE:
    _logger.info("codeinterpreter-api adapter configured")
else:
    _logger.debug("codeinterpreter-api adapter not configured")
