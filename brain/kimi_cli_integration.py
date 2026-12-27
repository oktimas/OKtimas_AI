"""Kimi CLI integration for OKTIMAS.

Kimi CLI (unverified) [300] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MoonshotAI/kimi-cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIMI_CLI_URL',)
_KIMI_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIMI_CLI_ENDPOINT = _val
        break
_KIMI_CLI_AVAILABLE = bool(_KIMI_CLI_ENDPOINT)
_KIMI_CLI_IMPORT_ERROR = None if _KIMI_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kimi CLI adapter"
)


_logger = logging.getLogger("oktimas.kimi_cli")


def is_kimi_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIMI_CLI_AVAILABLE


def kimi_cli_memory_add(text: str, namespace: str = "kimi_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the Kimi CLI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kimi_cli_memory_search(query: str, namespace: str = "kimi_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for Kimi CLI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kimi_cli_get_info() -> dict:
    """Return Kimi CLI integration info for discovery/registry."""
    return {
        "name": "Kimi CLI",
        "repo": "https://github.com/MoonshotAI/kimi-cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIMI_CLI_AVAILABLE,
        "load_error": _KIMI_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kimi_cli_available",
            "kimi_cli_memory_add",
            "kimi_cli_memory_search",
        ],
    }


__all__ = [
    "is_kimi_cli_available",
    "kimi_cli_memory_add",
    "kimi_cli_memory_search",
    "kimi_cli_get_info",
]

if _KIMI_CLI_AVAILABLE:
    _logger.info("Kimi CLI adapter configured")
else:
    _logger.debug("Kimi CLI adapter not configured")
