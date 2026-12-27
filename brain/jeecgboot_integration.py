"""JeecgBoot integration for OKTIMAS.

JeecgBoot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jeecgboot/jeecgboot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JEECGBOOT_URL',)
_JEECGBOOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JEECGBOOT_ENDPOINT = _val
        break
_JEECGBOOT_AVAILABLE = bool(_JEECGBOOT_ENDPOINT)
_JEECGBOOT_IMPORT_ERROR = None if _JEECGBOOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JeecgBoot adapter"
)


_logger = logging.getLogger("oktimas.jeecgboot")


def is_jeecgboot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JEECGBOOT_AVAILABLE


def jeecgboot_memory_add(text: str, namespace: str = "jeecgboot") -> str:
    """Store a note in the OKTIMAS memory layer under the JeecgBoot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jeecgboot_memory_search(query: str, namespace: str = "jeecgboot", k: int = 3) -> list:
    """Search OKTIMAS memory for JeecgBoot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jeecgboot_get_info() -> dict:
    """Return JeecgBoot integration info for discovery/registry."""
    return {
        "name": "JeecgBoot",
        "repo": "https://github.com/jeecgboot/jeecgboot",
        "license": "unverified",
        "kind": "adapter",
        "available": _JEECGBOOT_AVAILABLE,
        "load_error": _JEECGBOOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jeecgboot_available",
            "jeecgboot_memory_add",
            "jeecgboot_memory_search",
        ],
    }


__all__ = [
    "is_jeecgboot_available",
    "jeecgboot_memory_add",
    "jeecgboot_memory_search",
    "jeecgboot_get_info",
]

if _JEECGBOOT_AVAILABLE:
    _logger.info("JeecgBoot adapter configured")
else:
    _logger.debug("JeecgBoot adapter not configured")
