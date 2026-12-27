"""Snipe-IT — IT asset contract (repo #44).

Upstream: https://github.com/grokability/snipe-it
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent implementation of Snipe-IT's public
hardware API payload/response contract.

Ops (offline, deterministic)
    asset_payload(asset_tag, name, ...)   POST /api/v1/hardware payload
    normalize_asset(asset)                asset JSON -> compact record
    warranty_summary(assets, now, days)   expiring/expired counts
    api_url(base, path)                   /api/v1/... builder
    info()

Safety
    * Fully offline; no token/server needed here.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timezone
from typing import Any, Dict, List

REPO = "https://github.com/grokability/snipe-it"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _date(value: Any) -> str:
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", _text(value, 40))
    return match.group(1) if match else ""


def asset_payload(asset_tag: str, name: str, model_id: Any, status_id: Any = 1,
                  serial: str = "", purchase_date: str = "",
                  warranty_months: Any = 0, notes: str = "") -> Dict[str, Any]:
    """Build a Snipe-IT hardware create payload (offline)."""
    tag = _text(asset_tag, 120)
    label = _text(name, 200)
    if not tag:
        return {"ok": False, "error": "asset_tag is required"}
    if not label:
        return {"ok": False, "error": "name is required"}
    try:
        model = int(model_id)
        status = int(status_id or 1)
    except Exception:
        return {"ok": False, "error": "model_id/status_id must be integers"}
    payload: Dict[str, Any] = {"asset_tag": tag, "name": label,
                               "model_id": model, "status_id": status}
    if serial:
        payload["serial"] = _text(serial, 200)
    if purchase_date:
        day = _date(purchase_date)
        if not day:
            return {"ok": False, "error": "purchase_date must be YYYY-MM-DD"}
        payload["purchase_date"] = day
    try:
        months = int(warranty_months or 0)
    except Exception:
        return {"ok": False, "error": "warranty_months must be an integer"}
    if months:
        payload["warranty_months"] = max(0, min(months, 240))
    if notes:
        payload["notes"] = _text(notes, 2000)
    return {"ok": True, "payload": payload, "endpoint": "/api/v1/hardware"}


def normalize_asset(item: Any) -> Dict[str, Any]:
    """Normalize a Snipe-IT asset JSON object (offline)."""
    if not isinstance(item, dict):
        raise ValueError("asset must be a mapping")
    model = item.get("model") if isinstance(item.get("model"), dict) else {}
    status = item.get("status_label") if isinstance(item.get("status_label"), dict) else {}
    return {
        "id": item.get("id"),
        "asset_tag": _text(item.get("asset_tag"), 120),
        "name": _text(item.get("name"), 200),
        "model": _text(model.get("name"), 200),
        "status": _text(status.get("name"), 120),
        "serial": _text(item.get("serial"), 200),
        "assigned_to": _text(item.get("assigned_to"), 200),
        "purchase_date": _date(item.get("purchase_date")),
        "warranty_expires": _date((item.get("warranty_expires") or {}).get("date")
                                  if isinstance(item.get("warranty_expires"), dict)
                                  else item.get("warranty_expires")),
    }


def warranty_summary(assets: Any, now: str = "", days: int = 30) -> Dict[str, Any]:
    """Count warranties expired / expiring within N days (offline)."""
    if not isinstance(assets, (list, tuple)):
        return {"ok": False, "error": "assets must be a list"}
    today = _date(now) or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        from datetime import timedelta

        horizon = (datetime.strptime(today, "%Y-%m-%d") + timedelta(days=max(0, int(days)))).strftime("%Y-%m-%d")
    except Exception:
        return {"ok": False, "error": "now must be YYYY-MM-DD"}
    expired = expiring = active = missing = 0
    soon: List[Dict[str, Any]] = []
    for asset in assets:
        try:
            rec = normalize_asset(asset)
        except Exception:
            continue
        expiry = rec["warranty_expires"]
        if not expiry:
            missing += 1
            continue
        if expiry < today:
            expired += 1
        elif expiry <= horizon:
            expiring += 1
            soon.append({"asset_tag": rec["asset_tag"], "warranty_expires": expiry})
        else:
            active += 1
    soon.sort(key=lambda r: r["warranty_expires"])
    return {"ok": True, "today": today, "horizon": horizon,
            "expired": expired, "expiring": expiring, "active": active,
            "missing": missing, "expiring_soon": soon[:50]}


def api_url(base: str, path: str = "/api/v1/hardware") -> Dict[str, Any]:
    """Build a Snipe-IT API URL (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    route = _text(path, 200)
    if not route.startswith("/api/v1/"):
        return {"ok": False, "error": "path must start with /api/v1/"}
    return {"ok": True, "url": root + route}


def info() -> Dict[str, Any]:
    return {
        "number": 44,
        "name": "Snipe-IT",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["asset_payload", "normalize_asset", "warranty_summary", "api_url", "info"],
        "native_tools": ["snipe_payload", "snipe_asset", "snipe_warranty", "snipe_info"],
        "note": "independent hardware API contract; AGPL code not copied",
    }


def tool_payload(asset_tag: str, name: str, model_id: Any, status_id: Any = 1,
                 serial: str = "", purchase_date: str = "",
                 warranty_months: Any = 0, notes: str = "") -> Dict[str, Any]:
    return asset_payload(asset_tag, name, model_id, status_id, serial,
                         purchase_date, warranty_months, notes)


def tool_asset(item: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "asset": normalize_asset(item)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_warranty(assets: Any, now: str = "", days: int = 30) -> Dict[str, Any]:
    return warranty_summary(assets, now, days)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "asset_payload", "normalize_asset",
           "warranty_summary", "api_url", "info", "tool_payload",
           "tool_asset", "tool_warranty", "tool_info"]
