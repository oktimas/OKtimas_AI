"""ansible integration for OKTIMAS.

ansible (license GPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ansible/ansible

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANSIBLE_ANSIBLE_URL',)
_ANSIBLE_ANSIBLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANSIBLE_ANSIBLE_ENDPOINT = _val
        break
_ANSIBLE_ANSIBLE_AVAILABLE = bool(_ANSIBLE_ANSIBLE_ENDPOINT)
_ANSIBLE_ANSIBLE_IMPORT_ERROR = None if _ANSIBLE_ANSIBLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ansible adapter"
)


_logger = logging.getLogger("oktimas.ansible_ansible")


def is_ansible_ansible_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANSIBLE_ANSIBLE_AVAILABLE


def ansible_ansible_memory_add(text: str, namespace: str = "ansible_ansible") -> str:
    """Store a note in the OKTIMAS memory layer under the ansible namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ansible_ansible_memory_search(query: str, namespace: str = "ansible_ansible", k: int = 3) -> list:
    """Search OKTIMAS memory for ansible notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ansible_ansible_get_info() -> dict:
    """Return ansible integration info for discovery/registry."""
    return {
        "name": "ansible",
        "repo": "https://github.com/ansible/ansible",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _ANSIBLE_ANSIBLE_AVAILABLE,
        "load_error": _ANSIBLE_ANSIBLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ansible_ansible_available",
            "ansible_ansible_memory_add",
            "ansible_ansible_memory_search",
        ],
    }


__all__ = [
    "is_ansible_ansible_available",
    "ansible_ansible_memory_add",
    "ansible_ansible_memory_search",
    "ansible_ansible_get_info",
]

if _ANSIBLE_ANSIBLE_AVAILABLE:
    _logger.info("ansible adapter configured")
else:
    _logger.debug("ansible adapter not configured")
