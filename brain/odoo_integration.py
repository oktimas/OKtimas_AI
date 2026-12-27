"""Odoo integration for OKTIMAS.

Provides Odoo capabilities integrated into the OKTIMAS framework.
Odoo is a suite of open source business apps (ERP, CRM, and more).

License: Odoo Community Edition is AGPL-3.0 (strong copyleft).
Original: https://github.com/odoo/odoo
GitHub API license field reports: NOASSERTION.

NOTE: No Odoo source is copied or vendored here. This is a reference
integration that exposes Odoo metadata and discovery through OKTIMAS.
Full Odoo functionality requires running odoo/odoo separately.
"""

from __future__ import annotations

import logging

_ODOO_AVAILABLE = True

_logger = logging.getLogger("oktimas.odoo")


def is_odoo_available() -> bool:
    """Check if Odoo integration is available in the current environment."""
    return _ODOO_AVAILABLE


def odoo_get_info() -> dict:
    """Return Odoo integration info for discovery/registry."""
    return {
        "name": "Odoo",
        "repo": "https://github.com/odoo/odoo",
        "license": "AGPL-3.0 (Community); GitHub API reports NOASSERTION",
        "available": _ODOO_AVAILABLE,
        "capabilities": [
            "is_odoo_available",
            "odoo_get_info",
            "odoo_memory_add",
            "odoo_memory_search",
        ],
    }


def odoo_memory_add(text: str, namespace: str = "odoo") -> str:
    """Add an Odoo record/note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def odoo_memory_search(query: str, namespace: str = "odoo", k: int = 3) -> list:
    """Search Odoo memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def odoo_record_output(agent_label: str, task: str, output: str) -> None:
    """Record an Odoo-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[odoo] {task[:80]}: {output[:300]}")


_integration = None


def get_odoo_integration():
    """Return the shared Odoo integration instance."""
    global _integration
    if _integration is None:
        _integration = _OdooIntegration()
    return _integration


class _OdooIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return odoo_get_info()

    def add_record(self, text: str) -> str:
        return odoo_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return odoo_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_odoo_available",
    "odoo_get_info",
    "odoo_memory_add",
    "odoo_memory_search",
    "odoo_record_output",
    "get_odoo_integration",
]

_logger.debug("Odoo integration loaded")