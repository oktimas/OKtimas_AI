"""Firefly III integration for OKTIMAS.

Provides select Firefly III capabilities integrated into the OKTIMAS framework.
Firefly III is a personal finance manager.

License: AGPL-3.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os
import requests

# Firefly III integration - only load if available
_FIREFLY_AVAILABLE = False

try:
    import requests
    _FIREFLY_AVAILABLE = True
except Exception:
    _FIREFLY_AVAILABLE = False

_logger = logging.getLogger("oktimas.firefly")


def is_firefly_available() -> bool:
    """Check if Firefly III is available (via API)."""
    return _FIREFLY_AVAILABLE


def firefly_get_info() -> dict:
    """Return Firefly III integration info."""
    return {
        "name": "Firefly III",
        "url": "https://github.com/firefly-iii/firefly-iii",
        "available": _FIREFLY_AVAILABLE,
        "note": "Requires Firefly III instance URL and personal access token",
    }


def _get_client():
    """Get API client configuration from environment."""
    url = os.getenv("FIREFLY_URL")
    token = os.getenv("FIREFLY_TOKEN")
    if not url or not token:
        return None, None, "FIREFLY_URL and FIREFLY_TOKEN env vars required"
    return url.rstrip("/"), token, None


def firefly_list_accounts() -> dict:
    """List accounts from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available (requests not installed)"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/accounts",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_create_transaction(data: dict) -> dict:
    """Create a transaction in Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/transactions",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.api+json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_get_summary() -> dict:
    """Get account summary from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/summary/basic",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_list_transactions(filters: dict = None) -> dict:
    """List transactions from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = filters or {}
        resp = requests.get(
            f"{url}/api/v1/transactions",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_get_transaction(transaction_id: str) -> dict:
    """Get a transaction from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/transactions/{transaction_id}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_list_categories(filters: dict = None) -> dict:
    """List categories from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = filters or {}
        resp = requests.get(
            f"{url}/api/v1/categories",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_create_category(data: dict) -> dict:
    """Create a category in Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/categories",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.api+json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_list_budgets(filters: dict = None) -> dict:
    """List budgets from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        params = filters or {}
        resp = requests.get(
            f"{url}/api/v1/budgets",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_create_budget(data: dict) -> dict:
    """Create a budget in Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/budgets",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.api+json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_create_account(data: dict) -> dict:
    """Create an account in Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/accounts",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.api+json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_memory_add(text: str, namespace: str = "firefly") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firefly_memory_search(
    query: str, namespace: str = "firefly", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def firefly_list_tags(filters: dict = None) -> dict:
    """List tags from Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/tags",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            params=filters or {},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def firefly_create_tag(data: dict) -> dict:
    """Create a tag in Firefly III."""
    if not _FIREFLY_AVAILABLE:
        return {"error": "Firefly III not available"}
    url, token, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/tags",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json=data,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


__all__ = [
    "firefly_create_tag",
    "firefly_list_tags",
    "is_firefly_available",
    "firefly_get_info",
    "firefly_list_accounts",
    "firefly_create_account",
    "firefly_list_transactions",
    "firefly_get_transaction",
    "firefly_create_transaction",
    "firefly_list_categories",
    "firefly_create_category",
    "firefly_list_budgets",
    "firefly_create_budget",
    "firefly_get_summary",
    "firefly_memory_add",
    "firefly_memory_search",
]

if _FIREFLY_AVAILABLE:
    _logger.info("Firefly III integration loaded successfully")
else:
    _logger.debug("Firefly III not available - integration will be no-op")