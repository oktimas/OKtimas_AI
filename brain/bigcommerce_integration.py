"""BigCommerce integration for OKTIMAS — official Bigcommerce Python SDK.

Official artefact
-----------------
* Repo   : https://github.com/bigcommerce/bigcommerce-api-python (MIT)
* Package: ``bigcommerce==0.23.4`` (PyPI)
* API    : BigCommerce REST Admin API via ``bigcommerce.api.BigcommerceApi``.

Verified SDK usage (offline):
    from bigcommerce.api import BigcommerceApi
    api = BigcommerceApi(client_id=..., store_hash=..., access_token=...)
    api.Products.all() / api.Products.get(id)
    api.Orders.all() / api.Customers.all()

Safety
------
* Import never blocked; SDK missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``BIGCOMMERCE_ENV=sandbox``). Production double-gated:
  ``BIGCOMMERCE_ENV=production`` + ``BIGCOMMERCE_ALLOW_LIVE=1`` (Tier 3).
* Write calls (create/update) require ``BIGCOMMERCE_ALLOW_WRITE=1``.
* Secrets only from env: ``BIGCOMMERCE_STORE_HASH``, ``BIGCOMMERCE_CLIENT_ID``,
  ``BIGCOMMERCE_ACCESS_TOKEN``.

Attribution: Bigcommerce Python API SDK — MIT, Copyright BigCommerce.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.bigcommerce")

_REPO_URL = "https://github.com/bigcommerce/bigcommerce-api-python"
_LICENSE = "MIT"
_PACKAGE = "bigcommerce"
_ENV_KEYS = ("BIGCOMMERCE_STORE_HASH", "BIGCOMMERCE_CLIENT_ID",
             "BIGCOMMERCE_ACCESS_TOKEN", "BIGCOMMERCE_ENV",
             "BIGCOMMERCE_ALLOW_LIVE", "BIGCOMMERCE_ALLOW_WRITE")


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        from bigcommerce.api import BigcommerceApi  # type: ignore
        return BigcommerceApi
    except Exception:  # pragma: no cover
        return None


def is_bigcommerce_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def _env_state(require_write: bool = False) -> dict[str, Any]:
    env = (os.getenv("BIGCOMMERCE_ENV") or "sandbox").strip().lower()
    store_hash = (os.getenv("BIGCOMMERCE_STORE_HASH") or "").strip()
    client_id = (os.getenv("BIGCOMMERCE_CLIENT_ID") or "").strip()
    token = (os.getenv("BIGCOMMERCE_ACCESS_TOKEN") or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "BIGCOMMERCE_ENV must be 'sandbox' or 'production', got %r" % env}
    if not store_hash or not client_id or not token:
        return {"ok": False, "env": env,
                "error": ("missing credentials: set BIGCOMMERCE_STORE_HASH, "
                          "BIGCOMMERCE_CLIENT_ID and BIGCOMMERCE_ACCESS_TOKEN")}
    if env == "production" and os.getenv("BIGCOMMERCE_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production BigCommerce refused: set BIGCOMMERCE_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("BIGCOMMERCE_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set BIGCOMMERCE_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "store_hash": store_hash,
            "client_id": client_id, "access_token": token}


def bigcommerce_config_summary() -> dict[str, Any]:
    env = (os.getenv("BIGCOMMERCE_ENV") or "sandbox").strip().lower()
    state = _env_state()
    return {
        "env": env,
        "ready": bool(state.get("ok")),
        "store_hash_present": bool(os.getenv("BIGCOMMERCE_STORE_HASH")),
        "client_id_present": bool(os.getenv("BIGCOMMERCE_CLIENT_ID")),
        "access_token_present": bool(os.getenv("BIGCOMMERCE_ACCESS_TOKEN")),
        "live_gate": "BIGCOMMERCE_ALLOW_LIVE=1",
        "write_gate": "BIGCOMMERCE_ALLOW_WRITE=1",
        "error": state.get("error") if not state.get("ok") else "",
    }


def _client() -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False,
                      "error": "bigcommerce SDK not installed: pip install bigcommerce==0.23.4"}
    state = _env_state()
    if not state.get("ok"):
        return None, dict(state)
    try:
        api = sdk(client_id=state["client_id"], store_hash=state["store_hash"],
                  access_token=state["access_token"])
        return api, {"ok": True, "env": state["env"]}
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool, dict, list)):
        return value
    for attr in ("to_dict", "dict"):
        fn = getattr(value, attr, None)
        if callable(fn):
            try:
                return fn()
            except Exception:
                pass
    data = getattr(value, "__dict__", None)
    if isinstance(data, dict):
        return {k: (v if isinstance(v, (str, int, float, bool, dict, list, type(None)))
                    else str(v)) for k, v in data.items()}
    return str(value)


def _call(resource: str, method: str, *args: Any, require_write: bool = False,
          **kwargs: Any) -> dict[str, Any]:
    client, info = _client()
    if client is None:
        return dict(info)
    if require_write:
        gate = _env_state(require_write=True)
        if not gate.get("ok"):
            return dict(gate)
    try:
        target = getattr(client, resource)
        result = getattr(target, method)(*args, **kwargs)
    except Exception as exc:
        return {"ok": False, "env": info.get("env"),
                "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "env": info.get("env"), "data": _plain(result)}


# --------------------------------------------------------------------------- #
# reads
# --------------------------------------------------------------------------- #
def bigcommerce_list_products(limit: int = 50, page: int = 1) -> dict[str, Any]:
    return _call("Products", "all", limit=int(limit or 50), page=int(page or 1))


def bigcommerce_get_product(product_id: str) -> dict[str, Any]:
    product_id = str(product_id or "").strip()
    if not product_id:
        return {"ok": False, "error": "product_id is required"}
    return _call("Products", "get", product_id)


def bigcommerce_list_orders(limit: int = 50, page: int = 1) -> dict[str, Any]:
    return _call("Orders", "all", limit=int(limit or 50), page=int(page or 1))


def bigcommerce_get_order(order_id: str) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    return _call("Orders", "get", order_id)


def bigcommerce_list_customers(limit: int = 50, page: int = 1) -> dict[str, Any]:
    return _call("Customers", "all", limit=int(limit or 50), page=int(page or 1))


def bigcommerce_get_customer(customer_id: str) -> dict[str, Any]:
    customer_id = str(customer_id or "").strip()
    if not customer_id:
        return {"ok": False, "error": "customer_id is required"}
    return _call("Customers", "get", customer_id)


def bigcommerce_list_brands(limit: int = 50) -> dict[str, Any]:
    return _call("Brands", "all", limit=int(limit or 50))


def bigcommerce_list_categories(limit: int = 50) -> dict[str, Any]:
    return _call("Categories", "all", limit=int(limit or 50))


# --------------------------------------------------------------------------- #
# writes (gated)
# --------------------------------------------------------------------------- #
def bigcommerce_create_product(data: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "data must be a mapping"}
    return _call("Products", "create", dict(data), require_write=True)


def bigcommerce_update_order(order_id: str, data: Mapping[str, Any]) -> dict[str, Any]:
    order_id = str(order_id or "").strip()
    if not order_id:
        return {"ok": False, "error": "order_id is required"}
    if not isinstance(data, Mapping):
        return {"ok": False, "error": "data must be a mapping"}
    return _call("Orders", "update", order_id, dict(data), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def bigcommerce_get_info() -> dict[str, Any]:
    return {
        "name": "BigCommerce",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_bigcommerce_available(),
        "env_required": ["BIGCOMMERCE_STORE_HASH", "BIGCOMMERCE_CLIENT_ID",
                         "BIGCOMMERCE_ACCESS_TOKEN"],
        "env_present": {
            "BIGCOMMERCE_STORE_HASH": bool(os.getenv("BIGCOMMERCE_STORE_HASH")),
            "BIGCOMMERCE_CLIENT_ID": bool(os.getenv("BIGCOMMERCE_CLIENT_ID")),
            "BIGCOMMERCE_ACCESS_TOKEN": bool(os.getenv("BIGCOMMERCE_ACCESS_TOKEN")),
        },
        "default_env": "sandbox",
        "live_gate": "BIGCOMMERCE_ENV=production + BIGCOMMERCE_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "BIGCOMMERCE_ALLOW_WRITE=1",
        "capabilities": [
            "is_bigcommerce_available",
            "bigcommerce_config_summary",
            "bigcommerce_list_products",
            "bigcommerce_get_product",
            "bigcommerce_list_orders",
            "bigcommerce_get_order",
            "bigcommerce_list_customers",
            "bigcommerce_get_customer",
            "bigcommerce_list_brands",
            "bigcommerce_list_categories",
            "bigcommerce_create_product",
            "bigcommerce_update_order",
        ],
    }


__all__ = [
    "is_bigcommerce_available",
    "bigcommerce_get_info",
    "bigcommerce_config_summary",
    "bigcommerce_list_products",
    "bigcommerce_get_product",
    "bigcommerce_list_orders",
    "bigcommerce_get_order",
    "bigcommerce_list_customers",
    "bigcommerce_get_customer",
    "bigcommerce_list_brands",
    "bigcommerce_list_categories",
    "bigcommerce_create_product",
    "bigcommerce_update_order",
]
