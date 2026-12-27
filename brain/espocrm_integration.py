"""EspoCRM integration for OKTIMAS.

Provides EspoCRM capabilities integrated into the OKTIMAS framework.
EspoCRM is an open source CRM application.

License: GNU AGPL-3.0 (strong copyleft).
Original: https://github.com/espocrm/espocrm

NOTE: No AGPL-licensed EspoCRM source is copied or vendored here. This is a
reference integration that exposes CRM metadata and discovery through OKTIMAS.
Full EspoCRM functionality requires running espocrm/espocrm separately.
"""

from __future__ import annotations

import logging

_CRM_AVAILABLE = True

_logger = logging.getLogger("oktimas.espocrm")


def is_espocrm_available() -> bool:
    """Check if EspoCRM integration is available in the current environment."""
    return _CRM_AVAILABLE


def espocrm_get_info() -> dict:
    """Return EspoCRM integration info for discovery/registry."""
    return {
        "name": "EspoCRM",
        "repo": "https://github.com/espocrm/espocrm",
        "license": "AGPL-3.0",
        "available": _CRM_AVAILABLE,
        "capabilities": [
            "is_espocrm_available",
            "espocrm_get_info",
            "espocrm_memory_add",
            "espocrm_memory_search",
        ],
    }


def espocrm_memory_add(text: str, namespace: str = "espocrm") -> str:
    """Add an EspoCRM record/note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def espocrm_memory_search(query: str, namespace: str = "espocrm", k: int = 3) -> list:
    """Search EspoCRM memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def espocrm_record_output(agent_label: str, task: str, output: str) -> None:
    """Record an EspoCRM-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[espocrm] {task[:80]}: {output[:300]}")


_integration = None


def get_espocrm_integration():
    """Return the shared EspoCRM integration instance."""
    global _integration
    if _integration is None:
        _integration = _EspoCRMIntegration()
    return _integration


class _EspoCRMIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return espocrm_get_info()

    def add_record(self, text: str) -> str:
        return espocrm_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return espocrm_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_espocrm_available",
    "espocrm_get_info",
    "espocrm_memory_add",
    "espocrm_memory_search",
    "espocrm_record_output",
    "get_espocrm_integration",
]

_logger.debug("EspoCRM integration loaded")
