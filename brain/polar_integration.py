"""Polar — billing contract (600-list #551).

Upstream: https://github.com/polarsource/polar
License: **Apache-2.0** (verified via GitHub API 2026-12-10). No code is copied;
this module independently builds/parses Polar's public checkout/order payloads.

SAFETY: These are **payload builders only**. Nothing here talks to a payment
provider, charges money, or handles secrets. Live payment actions stay Tier-3 and
always need Hassan's explicit approval in a separate, gated step.

Ops (offline, deterministic)
    checkout_payload(product_id, success_url, ...)   checkout session body
    api_url(base, path)                              API URL builder
    normalize_order(order)                           order JSON -> record
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict

REPO = "https://github.com/polarsource/polar"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10); no code copied"
MAX_CENTS = 10_000_000  # 100,000.00 in major units — hard ceiling for any payload


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def checkout_payload(product_id: str, success_url: str = "",
                     amount_cents: Any = 0, currency: str = "USD") -> Dict[str, Any]:
    """Build a Polar checkout session payload (offline, no charges)."""
    product = _text(product_id, 120)
    if not product:
        return {"ok": False, "error": "product_id is required"}
    cur = _text(currency, 8).upper() or "USD"
    if not re.match(r"^[A-Z]{3}$", cur):
        return {"ok": False, "error": "currency must be a 3-letter code"}
    try:
        cents = int(amount_cents or 0)
    except Exception:
        return {"ok": False, "error": "amount_cents must be an integer"}
    if cents < 0 or cents > MAX_CENTS:
        return {"ok": False, "error": f"amount_cents must be 0..{MAX_CENTS}"}
    payload: Dict[str, Any] = {"product_id": product, "currency": cur}
    if success_url:
        url = _text(success_url, 400)
        if not url.startswith(("https://", "http://")):
            return {"ok": False, "error": "success_url must be http(s)"}
        payload["success_url"] = url
    if cents:
        payload["amount"] = cents
    return {"ok": True, "payload": payload, "endpoint": "/v1/checkouts",
            "live_payment": False,
            "safety": "payload only — charging needs a separate approved step"}


def api_url(base: str, path: str = "/v1/products") -> Dict[str, Any]:
    """Build a Polar API URL (offline; token never included)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith("https://"):
        return {"ok": False, "error": "base must be https"}
    route = _text(path, 200)
    if not route.startswith("/v1/"):
        return {"ok": False, "error": "path must start with /v1/"}
    return {"ok": True, "url": root + route}


def normalize_order(item: Any) -> Dict[str, Any]:
    """Normalize a Polar order object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("order must be a mapping")
    product = item.get("product") if isinstance(item.get("product"), dict) else {}
    try:
        amount = int(item.get("amount") or item.get("total_amount") or 0)
    except Exception:
        amount = 0
    return {
        "id": _text(item.get("id"), 80),
        "status": _text(item.get("status"), 40),
        "amount_cents": amount,
        "currency": _text(item.get("currency") or item.get("currency_code"), 8).upper(),
        "product": _text(product.get("name") or item.get("product_id"), 200),
        "created_at": _text(item.get("created_at"), 40),
        "customer_email": _text(item.get("customer_email"), 200),
    }


def info() -> Dict[str, Any]:
    return {
        "number": 551,
        "name": "Polar",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["checkout_payload", "api_url", "normalize_order", "info"],
        "native_tools": ["polar_checkout", "polar_url", "polar_order", "polar_info"],
        "safety": "builders only; live payments are Tier-3 and need explicit approval",
        "note": "independent checkout/order contract; Apache-2.0 code not copied",
    }


def tool_checkout(product_id: str, success_url: str = "",
                  amount_cents: Any = 0, currency: str = "USD") -> Dict[str, Any]:
    return checkout_payload(product_id, success_url, amount_cents, currency)


def tool_url(base: str, path: str = "/v1/products") -> Dict[str, Any]:
    return api_url(base, path)


def tool_order(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "order": normalize_order(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "MAX_CENTS", "checkout_payload", "api_url",
           "normalize_order", "info", "tool_checkout", "tool_url",
           "tool_order", "tool_info"]
