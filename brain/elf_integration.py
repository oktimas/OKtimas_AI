"""ELF integration for OKTIMAS.

ELF (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spacehunterz/emergent-learning-framework_elf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELF_URL',)
_ELF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELF_ENDPOINT = _val
        break
_ELF_AVAILABLE = bool(_ELF_ENDPOINT)
_ELF_IMPORT_ERROR = None if _ELF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ELF adapter"
)


_logger = logging.getLogger("oktimas.elf")


def is_elf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELF_AVAILABLE


def elf_memory_add(text: str, namespace: str = "elf") -> str:
    """Store a note in the OKTIMAS memory layer under the ELF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elf_memory_search(query: str, namespace: str = "elf", k: int = 3) -> list:
    """Search OKTIMAS memory for ELF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elf_get_info() -> dict:
    """Return ELF integration info for discovery/registry."""
    return {
        "name": "ELF",
        "repo": "https://github.com/spacehunterz/emergent-learning-framework_elf",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELF_AVAILABLE,
        "load_error": _ELF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elf_available",
            "elf_memory_add",
            "elf_memory_search",
        ],
    }


__all__ = [
    "is_elf_available",
    "elf_memory_add",
    "elf_memory_search",
    "elf_get_info",
]

if _ELF_AVAILABLE:
    _logger.info("ELF adapter configured")
else:
    _logger.debug("ELF adapter not configured")
