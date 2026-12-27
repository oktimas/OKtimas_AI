"""OpenEMS — energy-management Edge contract (repo #291).

Upstream: https://github.com/OpenEMS/openems
License: **AGPL-3.0** (verified via GitHub API 2026-12-10). No upstream code is
copied or linked; this module is an independent implementation of OpenEMS Edge's
public JSON-RPC 2.0 request/channel contract.

Ops (offline, deterministic)
    request(method, params, id)        JSON-RPC 2.0 request builder
    channel_address(component, channel)  "component/channel" checker
    summarize_config(config_json)      EdgeConfig components -> compact list
    info()

Safety
    * Fully offline; no Edge device needed.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/OpenEMS/openems"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == AGPL-3.0 (2026-12-10); no code copied"
METHODS = ("getEdgeConfig", "updateComponentConfig", "getChannelsValues",
           "subscribeChannels", "unsubscribeChannels", "setChannelValue",
           "getChannelValue", "createComponent", "deleteComponent")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def request(method: str, params: Dict[str, Any] = None, request_id: int = 1) -> Dict[str, Any]:
    """Build an OpenEMS Edge JSON-RPC 2.0 request (offline)."""
    name = _text(method, 60)
    if name not in METHODS:
        return {"ok": False, "error": f"method must be one of {METHODS}"}
    try:
        ident = int(request_id)
    except Exception:
        return {"ok": False, "error": "request_id must be an integer"}
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    payload = {"jsonrpc": "2.0", "id": ident, "method": name}
    if params:
        payload["params"] = {str(k): v for k, v in params.items()}
    return {"ok": True, "payload": payload, "method": name}


def channel_address(component: str, channel: str) -> Dict[str, Any]:
    """Validate an OpenEMS channel address like ``ess0/Soc`` (offline)."""
    comp = _text(component, 80)
    chan = _text(channel, 120)
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", comp):
        return {"ok": False, "error": "component must be alphanumeric/underscore"}
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", chan):
        return {"ok": False, "error": "channel must be alphanumeric/underscore"}
    return {"ok": True, "address": f"{comp}/{chan}"}


def summarize_config(payload: Any) -> Dict[str, Any]:
    """Summarize an OpenEMS EdgeConfig JSON (offline)."""
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if not isinstance(data, dict):
        return {"ok": False, "error": "config must be an object"}
    components = data.get("components") or data.get("things") or []
    if not isinstance(components, list):
        return {"ok": False, "error": "components must be a list"}
    rows: List[Dict[str, Any]] = []
    for item in components[:500]:
        if not isinstance(item, dict):
            continue
        props = item.get("properties") if isinstance(item.get("properties"), dict) else {}
        rows.append({
            "component_id": _text(item.get("componentId") or item.get("id"), 80),
            "factory_id": _text(item.get("factoryId"), 120),
            "alias": _text(item.get("alias"), 120),
            "enabled": props.get("enabled"),
        })
    return {"ok": True, "components": rows, "count": len(rows)}


def info() -> Dict[str, Any]:
    return {
        "number": 291,
        "name": "OpenEMS",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["request", "channel_address", "summarize_config", "info"],
        "native_tools": ["openems_request", "openems_channel", "openems_config", "openems_info"],
        "methods": list(METHODS),
        "note": "independent JSON-RPC/channel contract; AGPL code not copied or linked",
    }


def tool_request(method: str, params: Any = None, request_id: int = 1) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return request(method, params, request_id)


def tool_channel(component: str, channel: str) -> Dict[str, Any]:
    return channel_address(component, channel)


def tool_config(payload: Any) -> Dict[str, Any]:
    return summarize_config(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "METHODS", "request", "channel_address",
           "summarize_config", "info", "tool_request", "tool_channel",
           "tool_config", "tool_info"]
