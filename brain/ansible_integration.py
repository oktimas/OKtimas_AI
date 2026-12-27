"""Ansible integration for OKTIMAS.

Ansible (GPL-3.0-or-later) [382] — optional Python package bridge with OKTIMAS memory.
https://github.com/ansible/ansible

License: GPL-3.0-or-later. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANSIBLE_AVAILABLE = False
_ANSIBLE_IMPORT_ERROR = None
try:
    import ansible  # type: ignore
    _ANSIBLE_AVAILABLE = True
    _ANSIBLE_IMPORT_ERROR = None
except BaseException as exc:
    _ANSIBLE_AVAILABLE = False
    _ANSIBLE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ansible")
_ENV_REQUIRED = ()


def is_ansible_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANSIBLE_AVAILABLE


def ansible_memory_add(text: str, namespace: str = "ansible") -> str:
    """Store a note in the OKTIMAS memory layer under the Ansible namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ansible_memory_search(query: str, namespace: str = "ansible", k: int = 3) -> list:
    """Search OKTIMAS memory for Ansible notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ansible_get_info() -> dict:
    """Return Ansible integration info for discovery/registry."""
    info = {
        "name": "Ansible",
        "repo": "https://github.com/ansible/ansible",
        "license": "GPL-3.0-or-later",
        "package": "ansible",
        "available": _ANSIBLE_AVAILABLE,
        "load_error": _ANSIBLE_IMPORT_ERROR,
        "capabilities": [
            "is_ansible_available",
            "ansible_memory_add",
            "ansible_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ansible_available",
    "ansible_memory_add",
    "ansible_memory_search",
    "ansible_get_info",
]

if _ANSIBLE_AVAILABLE:
    _logger.info("Ansible integration loaded")
else:
    _logger.debug("Ansible not available - no-op bridge")
