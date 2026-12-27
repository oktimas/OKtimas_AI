"""gemini-cli integration for OKTIMAS.

gemini-cli (Apache-2.0) [33] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-gemini/gemini-cli

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEMINI_CLI_I2_URL',)
_GEMINI_CLI_I2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEMINI_CLI_I2_ENDPOINT = _val
        break
_GEMINI_CLI_I2_AVAILABLE = bool(_GEMINI_CLI_I2_ENDPOINT)
_GEMINI_CLI_I2_IMPORT_ERROR = None if _GEMINI_CLI_I2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gemini-cli adapter"
)


_logger = logging.getLogger("oktimas.gemini_cli_i2")


def is_gemini_cli_i2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEMINI_CLI_I2_AVAILABLE


def gemini_cli_i2_memory_add(text: str, namespace: str = "gemini_cli_i2") -> str:
    """Store a note in the OKTIMAS memory layer under the gemini-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gemini_cli_i2_memory_search(query: str, namespace: str = "gemini_cli_i2", k: int = 3) -> list:
    """Search OKTIMAS memory for gemini-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gemini_cli_i2_get_info() -> dict:
    """Return gemini-cli integration info for discovery/registry."""
    return {
        "name": "gemini-cli",
        "repo": "https://github.com/google-gemini/gemini-cli",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GEMINI_CLI_I2_AVAILABLE,
        "load_error": _GEMINI_CLI_I2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gemini_cli_i2_available",
            "gemini_cli_i2_memory_add",
            "gemini_cli_i2_memory_search",
        ],
    }


__all__ = [
    "is_gemini_cli_i2_available",
    "gemini_cli_i2_memory_add",
    "gemini_cli_i2_memory_search",
    "gemini_cli_i2_get_info",
]

if _GEMINI_CLI_I2_AVAILABLE:
    _logger.info("gemini-cli adapter configured")
else:
    _logger.debug("gemini-cli adapter not configured")
