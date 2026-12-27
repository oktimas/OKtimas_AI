"""wakatime/wakatime-cli integration for OKTIMAS.

wakatime/wakatime-cli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wakatime/wakatime-cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAKATIME_WAKATIME_CLI_URL',)
_WAKATIME_WAKATIME_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAKATIME_WAKATIME_CLI_ENDPOINT = _val
        break
_WAKATIME_WAKATIME_CLI_AVAILABLE = bool(_WAKATIME_WAKATIME_CLI_ENDPOINT)
_WAKATIME_WAKATIME_CLI_IMPORT_ERROR = None if _WAKATIME_WAKATIME_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wakatime/wakatime-cli adapter"
)


_logger = logging.getLogger("oktimas.wakatime_wakatime_cli")


def is_wakatime_wakatime_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAKATIME_WAKATIME_CLI_AVAILABLE


def wakatime_wakatime_cli_memory_add(text: str, namespace: str = "wakatime_wakatime_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the wakatime/wakatime-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wakatime_wakatime_cli_memory_search(query: str, namespace: str = "wakatime_wakatime_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for wakatime/wakatime-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wakatime_wakatime_cli_get_info() -> dict:
    """Return wakatime/wakatime-cli integration info for discovery/registry."""
    return {
        "name": "wakatime/wakatime-cli",
        "repo": "https://github.com/wakatime/wakatime-cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAKATIME_WAKATIME_CLI_AVAILABLE,
        "load_error": _WAKATIME_WAKATIME_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wakatime_wakatime_cli_available",
            "wakatime_wakatime_cli_memory_add",
            "wakatime_wakatime_cli_memory_search",
        ],
    }


__all__ = [
    "is_wakatime_wakatime_cli_available",
    "wakatime_wakatime_cli_memory_add",
    "wakatime_wakatime_cli_memory_search",
    "wakatime_wakatime_cli_get_info",
]

if _WAKATIME_WAKATIME_CLI_AVAILABLE:
    _logger.info("wakatime/wakatime-cli adapter configured")
else:
    _logger.debug("wakatime/wakatime-cli adapter not configured")
