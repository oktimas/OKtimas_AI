"""Frappe CRM integration for OKTIMAS.

Provides Frappe CRM capabilities integrated into the OKTIMAS framework.
Frappe CRM is a fully featured, open source CRM built on the Frappe Framework.

License: GNU AGPL-3.0 (strong copyleft).
Original: https://github.com/frappe/crm

NOTE: No AGPL-licensed Frappe CRM source is copied or vendored here. This is a
reference integration that exposes CRM metadata and discovery through OKTIMAS.
Full Frappe CRM functionality requires running frappe/crm separately.
"""

from __future__ import annotations

import logging

_CRM_AVAILABLE = True

_logger = logging.getLogger("oktimas.crm")


def is_crm_available() -> bool:
    """Check if Frappe CRM integration is available in the current environment."""
    return _CRM_AVAILABLE


def crm_get_info() -> dict:
    """Return Frappe CRM integration info for discovery/registry."""
    return {
        "name": "Frappe CRM",
        "repo": "https://github.com/frappe/crm",
        "license": "AGPL-3.0",
        "available": _CRM_AVAILABLE,
        "capabilities": [
            "is_crm_available",
            "crm_get_info",
            "crm_memory_add",
            "crm_memory_search",
        ],
    }


def crm_memory_add(text: str, namespace: str = "crm") -> str:
    """Add a CRM record/note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crm_memory_search(query: str, namespace: str = "crm", k: int = 3) -> list:
    """Search CRM memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crm_record_output(agent_label: str, task: str, output: str) -> None:
    """Record a CRM-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[crm] {task[:80]}: {output[:300]}")


_integration = None


def get_integration():
    """Return the shared Frappe CRM integration instance."""
    global _integration
    if _integration is None:
        _integration = _CrmIntegration()
    return _integration


class _CrmIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return crm_get_info()

    def add_record(self, text: str) -> str:
        return crm_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return crm_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_crm_available",
    "crm_get_info",
    "crm_memory_add",
    "crm_memory_search",
    "crm_record_output",
    "get_integration",
]

_logger.debug("Frappe CRM integration loaded")
