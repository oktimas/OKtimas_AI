"""mandiant/flare-vm integration for OKTIMAS.

mandiant/flare-vm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mandiant/flare-vm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MANDIANT_FLARE_VM_URL',)
_MANDIANT_FLARE_VM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANDIANT_FLARE_VM_ENDPOINT = _val
        break
_MANDIANT_FLARE_VM_AVAILABLE = bool(_MANDIANT_FLARE_VM_ENDPOINT)
_MANDIANT_FLARE_VM_IMPORT_ERROR = None if _MANDIANT_FLARE_VM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mandiant/flare-vm adapter"
)


_logger = logging.getLogger("oktimas.mandiant_flare_vm")


def is_mandiant_flare_vm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANDIANT_FLARE_VM_AVAILABLE


def mandiant_flare_vm_memory_add(text: str, namespace: str = "mandiant_flare_vm") -> str:
    """Store a note in the OKTIMAS memory layer under the mandiant/flare-vm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mandiant_flare_vm_memory_search(query: str, namespace: str = "mandiant_flare_vm", k: int = 3) -> list:
    """Search OKTIMAS memory for mandiant/flare-vm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mandiant_flare_vm_get_info() -> dict:
    """Return mandiant/flare-vm integration info for discovery/registry."""
    return {
        "name": "mandiant/flare-vm",
        "repo": "https://github.com/mandiant/flare-vm",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANDIANT_FLARE_VM_AVAILABLE,
        "load_error": _MANDIANT_FLARE_VM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mandiant_flare_vm_available",
            "mandiant_flare_vm_memory_add",
            "mandiant_flare_vm_memory_search",
        ],
    }


__all__ = [
    "is_mandiant_flare_vm_available",
    "mandiant_flare_vm_memory_add",
    "mandiant_flare_vm_memory_search",
    "mandiant_flare_vm_get_info",
]

if _MANDIANT_FLARE_VM_AVAILABLE:
    _logger.info("mandiant/flare-vm adapter configured")
else:
    _logger.debug("mandiant/flare-vm adapter not configured")
