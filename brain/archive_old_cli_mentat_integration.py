"""mentat integration for OKTIMAS.

mentat (Apache-2.0) [10] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AbanteAI/archive-old-cli-mentat

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCHIVE_OLD_CLI_MENTAT_URL',)
_ARCHIVE_OLD_CLI_MENTAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCHIVE_OLD_CLI_MENTAT_ENDPOINT = _val
        break
_ARCHIVE_OLD_CLI_MENTAT_AVAILABLE = bool(_ARCHIVE_OLD_CLI_MENTAT_ENDPOINT)
_ARCHIVE_OLD_CLI_MENTAT_IMPORT_ERROR = None if _ARCHIVE_OLD_CLI_MENTAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mentat adapter"
)


_logger = logging.getLogger("oktimas.archive_old_cli_mentat")


def is_archive_old_cli_mentat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCHIVE_OLD_CLI_MENTAT_AVAILABLE


def archive_old_cli_mentat_memory_add(text: str, namespace: str = "archive_old_cli_mentat") -> str:
    """Store a note in the OKTIMAS memory layer under the mentat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def archive_old_cli_mentat_memory_search(query: str, namespace: str = "archive_old_cli_mentat", k: int = 3) -> list:
    """Search OKTIMAS memory for mentat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def archive_old_cli_mentat_get_info() -> dict:
    """Return mentat integration info for discovery/registry."""
    return {
        "name": "mentat",
        "repo": "https://github.com/AbanteAI/archive-old-cli-mentat",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ARCHIVE_OLD_CLI_MENTAT_AVAILABLE,
        "load_error": _ARCHIVE_OLD_CLI_MENTAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_archive_old_cli_mentat_available",
            "archive_old_cli_mentat_memory_add",
            "archive_old_cli_mentat_memory_search",
        ],
    }


__all__ = [
    "is_archive_old_cli_mentat_available",
    "archive_old_cli_mentat_memory_add",
    "archive_old_cli_mentat_memory_search",
    "archive_old_cli_mentat_get_info",
]

if _ARCHIVE_OLD_CLI_MENTAT_AVAILABLE:
    _logger.info("mentat adapter configured")
else:
    _logger.debug("mentat adapter not configured")
