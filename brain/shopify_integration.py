"""Shopify integration for OKTIMAS — official Shopify Python API SDK.

Official artefact
-----------------
* Repo   : https://github.com/Shopify/shopify_python_api (MIT; archived upstream
           but SDK still published on PyPI as ``ShopifyAPI``)
* Package: ``ShopifyAPI==12.7.0`` (PyPI)
* API    : Admin REST API via ``shopify.Session`` + ``ShopifyResource`` helpers.

Verified SDK usage (offline):
    shopify.Session.setup(api_key=..., secret=...)
    session = shopify.Session("store.myshopify.com", api_version, access_token)
    shopify.ShopifyResource.activate_session(session)
    shopify.Customer.find() / shopify.Product.find() / shopify.Order.find()
    shopify.ShopifyResource.clear_session()

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Session activation is guarded by a lock and always cleared (finally).
* Sandbox default (``SHOPIFY_ENV=sandbox`` — dev store). Production double-gated:
  ``SHOPIFY_ENV=production`` + ``SHOPIFY_ALLOW_LIVE=1`` (Tier 3).
* Secrets only from env: ``SHOPIFY_SHOP_URL``, ``SHOPIFY_ACCESS_TOKEN``;
  never logged.

Attribution: Shopify Python API SDK — MIT, Copyright Shopify.
"""

from __future__ import annotations

import logging
import os
import threading
from typing import Any

_logger = logging.getLogger("oktimas.shopify")

_REPO_URL = "https://github.com/Shopify/shopify_python_api"
_LICENSE = "MIT"
_PACKAGE = "ShopifyAPI"
_ENV_KEYS = ("SHOPIFY_SHOP_URL", "SHOPIFY_ACCESS_TOKEN", "SHOPIFY_API_VERSION",
             "SHOPIFY_ENV", "SHOPIFY_ALLOW_LIVE")
_LOCK = threading.Lock()
_DEFAULT_VERSION = "2024-10"


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import shopify  # type: ignore
        return shopify
    except Exception:  # pragma: no cover
        return None


def is_shopify_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state() -> dict[str, Any]:
    env = (os.getenv("SHOPIFY_ENV") or "sandbox").strip().lower()
    shop_url = (os.getenv("SHOPIFY_SHOP_URL") or "").strip()
    token = (os.getenv("SHOPIFY_ACCESS_TOKEN") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "SHOPIFY_ENV must be 'sandbox' or 'production', got %r" % env}
    if not shop_url or not token:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set SHOPIFY_SHOP_URL "
                          "and SHOPIFY_ACCESS_TOKEN")}
    if env == "production" and os.getenv("SHOPIFY_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production Shopify refused: set SHOPIFY_ALLOW_LIVE=1 (Tier 3)"}
    return {"ok": True, "env": env, "shop_url": shop_url, "token": token,
            "api_version": (os.getenv("SHOPIFY_API_VERSION") or _DEFAULT_VERSION).strip()}


def shopify_config_summary() -> dict[str, Any]:
    env = (os.getenv("SHOPIFY_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "shop_url_present": bool(os.getenv("SHOPIFY_SHOP_URL")),
        "access_token_present": bool(os.getenv("SHOPIFY_ACCESS_TOKEN")),
        "api_version": (os.getenv("SHOPIFY_API_VERSION") or _DEFAULT_VERSION),
        "live_gate": "SHOPIFY_ALLOW_LIVE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _make_session() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "ShopifyAPI not installed: pip install ShopifyAPI==12.7.0"}
    state = _env_state()
    if not state.get("ok"):
        return None, state
    try:
        session = sdk.Session(state["shop_url"], state["api_version"], state["token"])
        return session, {"ok": True, "env": state["env"], "site": session.site}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _plain(resource: Any) -> Any:
    if resource is None or isinstance(resource, (str, int, float, bool, dict, list)):
        return resource
    for attr in ("to_dict", "attributes"):
        value = getattr(resource, attr, None)
        if callable(value):
            try:
                return value()
            except Exception:
                pass
        elif isinstance(value, dict):
            return value
    data = getattr(resource, "__dict__", None)
    return data if isinstance(data, dict) else str(resource)


def _with_session(fn: Any) -> dict[str, Any]:
    session, info = _make_session()
    if session is None:
        return dict(info)
    sdk = _sdk()
    with _LOCK:
        try:
            sdk.ShopifyResource.activate_session(session)
            result = fn(sdk)
        except Exception as exc:
            return {"ok": False, "env": info.get("env"),
                    "error": f"{type(exc).__name__}: {exc}"}
        finally:
            try:
                sdk.ShopifyResource.clear_session()
            except Exception:
                pass
    return {"ok": True, "env": info.get("env"), "data": _plain(result)}


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def shopify_get_shop() -> dict[str, Any]:
    return _with_session(lambda sdk: sdk.Shop.current())


def shopify_list_customers(limit: int = 50) -> dict[str, Any]:
    return _with_session(lambda sdk: sdk.Customer.find(limit=int(limit or 50)))


def shopify_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _with_session(lambda sdk: sdk.Customer.find(customer_id))


def shopify_list_products(limit: int = 50) -> dict[str, Any]:
    return _with_session(lambda sdk: sdk.Product.find(limit=int(limit or 50)))


def shopify_get_product(product_id: str) -> dict[str, Any]:
    product_id = str(product_id or "").strip()
    if not product_id:
        return {"ok": False, "error": "product_id is required"}
    return _with_session(lambda sdk: sdk.Product.find(product_id))


def shopify_list_orders(limit: int = 50, status: str = "") -> dict[str, Any]:
    kwargs: dict[str, Any] = {"limit": int(limit or 50)}
    if status:
        kwargs["status"] = str(status)
    return _with_session(lambda sdk: sdk.Order.find(**kwargs))


def shopify_get_order(order_id: str) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    return _with_session(lambda sdk: sdk.Order.find(order_id))


def shopify_list_locations() -> dict[str, Any]:
    return _with_session(lambda sdk: sdk.Location.find())


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def shopify_get_info() -> dict[str, Any]:
    return {
        "name": "Shopify Admin API",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_shopify_available(),
        "upstream_archived": True,
        "env_required": ["SHOPIFY_SHOP_URL", "SHOPIFY_ACCESS_TOKEN"],
        "env_present": {
            "SHOPIFY_SHOP_URL": bool(os.getenv("SHOPIFY_SHOP_URL")),
            "SHOPIFY_ACCESS_TOKEN": bool(os.getenv("SHOPIFY_ACCESS_TOKEN")),
        },
        "default_env": "sandbox",
        "api_version_default": _DEFAULT_VERSION,
        "live_gate": "SHOPIFY_ENV=production + SHOPIFY_ALLOW_LIVE=1 (Tier 3)",
        "capabilities": [
            "is_shopify_available",
            "shopify_config_summary",
            "shopify_get_shop",
            "shopify_list_customers",
            "shopify_get_customer",
            "shopify_list_products",
            "shopify_get_product",
            "shopify_list_orders",
            "shopify_get_order",
            "shopify_list_locations",
        ],
    }


__all__ = [
    "is_shopify_available",
    "shopify_get_info",
    "shopify_config_summary",
    "shopify_get_shop",
    "shopify_list_customers",
    "shopify_get_customer",
    "shopify_list_products",
    "shopify_get_product",
    "shopify_list_orders",
    "shopify_get_order",
    "shopify_list_locations",
]
