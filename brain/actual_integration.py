"""Actual Budget integration for OKTIMAS.

Provides select Actual Budget capabilities integrated into the OKTIMAS framework.
Actual Budget is a local-first personal finance app.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os

# Actual Budget integration — `requests` is imported ONCE, inside the guard.
# The previous version imported it unconditionally at module level as well,
# which pulled the whole requests/urllib3 stack into every registry start even
# when no Actual tool was ever called.
_ACTUAL_AVAILABLE = False

try:
    import requests
    _ACTUAL_AVAILABLE = True
except Exception:
    _ACTUAL_AVAILABLE = False

_logger = logging.getLogger("oktimas.actual")


def is_actual_available() -> bool:
    """Check if Actual Budget is available (via API)."""
    return _ACTUAL_AVAILABLE


def actual_get_info() -> dict:
    """Return Actual Budget integration info."""
    return {
        "name": "Actual Budget",
        "url": "https://github.com/actualbudget/actual",
        "available": _ACTUAL_AVAILABLE,
        "note": "Requires Actual Budget instance URL and API key",
    }


def _get_client():
    """Get API client configuration from environment."""
    url = os.getenv("ACTUAL_URL")
    key = os.getenv("ACTUAL_API_KEY")
    if not url or not key:
        return None, None, "ACTUAL_URL and ACTUAL_API_KEY env vars required"
    return url.rstrip("/"), key, None


def actual_sync() -> dict:
    """Trigger sync with Actual Budget server."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available (requests not installed)"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/sync",
            headers={"Authorization": f"Bearer {key}"},
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_list_accounts() -> dict:
    """List accounts from Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/accounts",
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_create_account(data: dict) -> dict:
    """Create an account in Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/accounts",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_list_transactions(account_id: str = "", limit: int = 100) -> dict:
    """Get transactions from Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = {"limit": limit}
        if account_id:
            params["account"] = account_id
        resp = requests.get(
            f"{url}/api/transactions",
            headers={"Authorization": f"Bearer {key}"},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_create_transaction(data: dict) -> dict:
    """Create a transaction in Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/transactions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_get_budget(budget_id: str) -> dict:
    """Get a budget from Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/budgets/{budget_id}",
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_memory_add(text: str, namespace: str = "actual") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def actual_memory_search(
    query: str, namespace: str = "actual", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def actual_list_budgets() -> dict:
    """List budgets from Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/budgets",
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_create_budget(data: dict) -> dict:
    """Create a budget in Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/budgets",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def actual_list_categories() -> dict:
    """List categories from Actual Budget."""
    if not _ACTUAL_AVAILABLE:
        return {"error": "Actual Budget not available"}
    url, key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/categories",
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


__all__ = [
    "actual_list_categories",
    "actual_create_budget",
    "actual_list_budgets",
    "is_actual_available",
    "actual_get_info",
    "actual_sync",
    "actual_list_accounts",
    "actual_create_account",
    "actual_list_transactions",
    "actual_create_transaction",
    "actual_get_budget",
    "actual_memory_add",
    "actual_memory_search",
]

if _ACTUAL_AVAILABLE:
    _logger.info("Actual Budget integration loaded successfully")
else:
    _logger.debug("Actual Budget not available - integration will be no-op")