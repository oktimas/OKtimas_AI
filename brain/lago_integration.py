"""Lago integration for OKTIMAS.

Provides select Lago capabilities integrated into the OKTIMAS framework.
Lago is an open-source billing and metering platform.

License: AGPL-3.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os
import requests

# Lago integration - only load if available
_LAGO_AVAILABLE = False

try:
    import requests
    _LAGO_AVAILABLE = True
except Exception:
    _LAGO_AVAILABLE = False

_logger = logging.getLogger("oktimas.lago")


def is_lago_available() -> bool:
    """Check if Lago is available (via API)."""
    return _LAGO_AVAILABLE


def lago_get_info() -> dict:
    """Return Lago integration info."""
    return {
        "name": "Lago",
        "url": "https://github.com/getlago/lago",
        "available": _LAGO_AVAILABLE,
        "note": "Requires Lago API URL and API key",
    }


def _get_client():
    """Get API client configuration from environment."""
    url = os.getenv("LAGO_API_URL", "https://api.getlago.com")
    api_key = os.getenv("LAGO_API_KEY")
    if not api_key:
        return None, None, "LAGO_API_KEY env var required"
    return url.rstrip("/"), api_key, None


def lago_list_customers() -> dict:
    """List customers from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available (requests not installed)"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/customers",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_customer(data: dict) -> dict:
    """Create a customer in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/customers",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json={"customer": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_list_subscriptions() -> dict:
    """List subscriptions from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/subscriptions",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_list_invoices() -> dict:
    """List invoices from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/invoices",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_billable_metric(data: dict) -> dict:
    """Create a billable metric in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.post(
            f"{url}/api/v1/billable_metrics",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
            json={"billable_metric": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_memory_add(text: str, namespace: str = "lago") -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lago_memory_search(
    query: str, namespace: str = "lago", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def lago_create_subscription(data: dict) -> dict:
    """Create a subscription in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/subscriptions",
            headers={"Authorization": f"Bearer {api_key}",
                     "Accept": "application/json",
                     "Content-Type": "application/json"},
            json={"subscription": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_list_plans() -> dict:
    """List plans from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/plans",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_plan(data: dict) -> dict:
    """Create a plan in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/plans",
            headers={"Authorization": f"Bearer {api_key}",
                     "Accept": "application/json",
                     "Content-Type": "application/json"},
            json={"plan": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_invoice(data: dict) -> dict:
    """Create a one-off invoice in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/invoices",
            headers={"Authorization": f"Bearer {api_key}",
                     "Accept": "application/json",
                     "Content-Type": "application/json"},
            json={"invoice": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_list_events() -> dict:
    """List billable events from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/events",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_event(data: dict) -> dict:
    """Send a billable event to Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/events",
            headers={"Authorization": f"Bearer {api_key}",
                     "Accept": "application/json",
                     "Content-Type": "application/json"},
            json={"event": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_list_coupons() -> dict:
    """List coupons from Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    try:
        resp = requests.get(
            f"{url}/api/v1/coupons",
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def lago_create_coupon(data: dict) -> dict:
    """Create a coupon in Lago."""
    if not _LAGO_AVAILABLE:
        return {"error": "Lago not available"}
    url, api_key, err = _get_client()
    if err:
        return {"error": err}
    if not isinstance(data, dict):
        return {"error": "data must be a dict"}
    try:
        resp = requests.post(
            f"{url}/api/v1/coupons",
            headers={"Authorization": f"Bearer {api_key}",
                     "Accept": "application/json",
                     "Content-Type": "application/json"},
            json={"coupon": data},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


__all__ = [
    "lago_create_coupon",
    "lago_list_coupons",
    "lago_create_event",
    "lago_list_events",
    "lago_create_invoice",
    "lago_create_plan",
    "lago_list_plans",
    "lago_create_subscription",
    "is_lago_available",
    "lago_get_info",
    "lago_list_customers",
    "lago_create_customer",
    "lago_list_subscriptions",
    "lago_list_invoices",
    "lago_create_billable_metric",
    "lago_memory_add",
    "lago_memory_search",
]

if _LAGO_AVAILABLE:
    _logger.info("Lago integration loaded successfully")
else:
    _logger.debug("Lago not available - integration will be no-op")