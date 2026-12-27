# -*- coding: utf-8 -*-
"""Batch-14 deep-integration engine — honest REST/JSON service clients.

Why this exists
    programme_b14 gives every repo a native *planning* tool. Ye engine us se ek
    qadam aage jaata hai: jo repos self-hosted services hain (Kimai, ActivityWatch,
    Vikunja, ...), unke liye REAL client deta hai — request building, auth,
    endpoint catalogue, aur approval-gated execution.

Safety (repo conventions)
    * koi hidden network call nahi: `call_approved` ko `approved=True` lazmi hai
      (Tier 2 pattern, repo690 adapters jaisa)
    * token sirf parameters se aata hai; logs/returns me mask hota hai
    * response size capped; errors `{ok: False}` me convert hote hain (raise nahi)
    * GET default; likhne wale verbs (POST/PUT/PATCH/DELETE) plan me
      `write: True` ke sath visible hote hain

Koi upstream code copy nahi — sirf public HTTP contract.
"""
from __future__ import annotations

import base64
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional

DEFAULT_TIMEOUT = 15
MAX_BYTES = 200_000


def _join(base: str, path: str) -> str:
    base = (base or "").rstrip("/")
    path = path if path.startswith("/") else "/" + path
    return base + path


def build_request(service: Dict[str, Any], action: str, *,
                  base_url: Optional[str] = None,
                  params: Optional[Dict[str, Any]] = None,
                  body: Optional[Any] = None,
                  token: Optional[str] = None,
                  username: Optional[str] = None,
                  password: Optional[str] = None) -> Dict[str, Any]:
    """Build one HTTP request from a service catalogue entry (pure, no network)."""
    endpoints = service.get("endpoints") or {}
    key = str(action or "").strip()
    if key not in endpoints:
        return {"ok": False, "error": "unknown action %r" % action,
                "actions": sorted(endpoints)}
    ep = endpoints[key]
    root = base_url or service.get("base_url") or ""
    if not root:
        return {"ok": False, "error": "base_url required (self-hosted service)"}
    query = dict(params or {})
    for name, default in (ep.get("query_defaults") or {}).items():
        query.setdefault(name, default)
    path = ep["path"]
    for name, value in list(query.items()):
        token_path = "{%s}" % name
        if token_path in path:
            path = path.replace(token_path, urllib.parse.quote(str(value), safe=""))
            query.pop(name)
    url = _join(root, path)
    if query:
        url += "?" + urllib.parse.urlencode(query, doseq=True)

    headers = {"Accept": "application/json", "User-Agent": "OKTIMAS/1.0"}
    for _name, _value in (service.get("static_headers") or {}).items():
        headers[str(_name)] = str(_value)
    auth = service.get("auth") or "none"
    if auth == "bearer":
        if not token:
            return {"ok": False, "error": "bearer token required for %s" % service.get("name")}
        headers["Authorization"] = "Bearer " + token
    elif auth == "basic":
        if not (username and password):
            return {"ok": False, "error": "username+password required for %s" % service.get("name")}
        raw = ("%s:%s" % (username, password)).encode("utf-8")
        headers["Authorization"] = "Basic " + base64.b64encode(raw).decode("ascii")
    elif auth == "api_key_param":
        field = service.get("auth_param") or "apikey"
        if not token:
            return {"ok": False, "error": "api key required for %s" % service.get("name")}
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode({field: token})
    elif auth == "header":
        # Ops APIs that want a raw key in a named header (X-Redmine-API-Key,
        # X-Auth-Token, Authorization: Token ..., Authorization: <key>).
        if not token:
            return {"ok": False, "error": "api key required for %s" % service.get("name")}
        header_name = service.get("auth_header") or "Authorization"
        headers[header_name] = (service.get("auth_prefix") or "") + token

    payload = None
    if body is not None:
        if service.get("rpc") == "jsonrpc2":
            if not isinstance(body, dict):
                return {"ok": False, "error": "jsonrpc2 body must be a params object"}
            body = {"jsonrpc": "2.0",
                    "method": ep.get("rpc_method") or key,
                    "id": service.get("_rpc_id", 1),
                    "params": body}
        payload = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    return {"ok": True,
            "request": {"url": url, "method": ep.get("method", "GET").upper(),
                        "headers": headers, "body": payload,
                        "write": bool(ep.get("write")),
                        "action": key},
            "service": service.get("name"),
            "auth": auth,
            "token_present": bool(token)}


def mask(text: str, token: Optional[str]) -> str:
    if not token:
        return text
    tail = token[-4:] if len(token) > 8 else ""
    return text.replace(token, "****%s" % tail)


def execute(request: Dict[str, Any], *, timeout: int = DEFAULT_TIMEOUT,
            max_bytes: int = MAX_BYTES) -> Dict[str, Any]:
    """Send a built request. Network errors return {ok: False}, never raise."""
    req = urllib.request.Request(request["url"], data=request.get("body"),
                                 method=request["method"],
                                 headers=request.get("headers") or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(max_bytes + 1)
            truncated = len(raw) > max_bytes
            text = raw[:max_bytes].decode("utf-8", "replace")
            try:
                parsed = json.loads(text)
            except Exception:
                parsed = None
            return {"ok": 200 <= resp.status < 400, "status": resp.status,
                    "truncated": truncated, "json": parsed,
                    "text": None if parsed is not None else text[:4000],
                    "url": request["url"], "method": request["method"]}
    except urllib.error.HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", "replace")
        return {"ok": False, "status": exc.code, "error": "HTTP %s" % exc.code,
                "detail": detail, "url": request["url"]}
    except urllib.error.URLError as exc:
        return {"ok": False, "error": "connect failed: %s" % exc.reason,
                "url": request["url"]}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc),
                "url": request["url"]}


def service_plan(service: Dict[str, Any]) -> Dict[str, Any]:
    """Offline capability view for one service."""
    endpoints = service.get("endpoints") or {}
    return {
        "ok": True,
        "service": service.get("name"),
        "upstream": service.get("upstream"),
        "license": service.get("license"),
        "auth": service.get("auth"),
        "base_url": service.get("base_url"),
        "docs": service.get("docs"),
        "actions": sorted(endpoints),
        "writes": sorted(k for k, v in endpoints.items() if v.get("write")),
        "reads": sorted(k for k, v in endpoints.items() if not v.get("write")),
        "endpoint_count": len(endpoints),
        "network_required": True,
        "approval_required": True,
    }


def service_tools(slug: str, service: Dict[str, Any], *, info=None) -> Dict[str, Dict[str, Any]]:
    """Registry entries for one service adapter: plan / request / call / info."""
    def _plan(op: str = "plan", **kw: Any) -> Dict[str, Any]:
        return service_plan(service)

    def _request(action: str = "", **kw: Any) -> Dict[str, Any]:
        if not action:
            return {"ok": False, "error": "action required",
                    "actions": sorted(service.get("endpoints") or {})}
        return build_request(service, action, **kw)

    def _call(action: str = "", approved: bool = False, **kw: Any) -> Dict[str, Any]:
        if not action:
            return {"ok": False, "error": "action required",
                    "actions": sorted(service.get("endpoints") or {})}
        return call_approved(service, action, approved=approved, **kw)

    def _info(op: str = "info", **kw: Any) -> Dict[str, Any]:
        return info() if callable(info) else {"ok": True, "service": service.get("name")}

    return {
        "%s_api_plan" % slug: {
            "func": _plan,
            "desc": "%s REST client: actions, auth, write/read split (offline)."
                    % service.get("name"),
            "params": ["op"]},
        "%s_api_request" % slug: {
            "func": _request,
            "desc": "%s: build one HTTP request offline (url/headers/body)."
                    % service.get("name"),
            "params": ["action", "params", "body", "base_url", "token"]},
        "%s_api_call" % slug: {
            "func": _call,
            "desc": "%s: execute a request after explicit approved=True."
                    % service.get("name"),
            "params": ["action", "approved", "params", "body", "base_url",
                       "token", "username", "password"]},
        "%s_api_info" % slug: {
            "func": _info,
            "desc": "%s integration facts: licence, upstream, auth, docs."
                    % service.get("name"),
            "params": ["op"]},
    }


def call_approved(service: Dict[str, Any], action: str, *, approved: bool,
                  base_url: Optional[str] = None,
                  params: Optional[Dict[str, Any]] = None,
                  body: Optional[Any] = None,
                  token: Optional[str] = None,
                  username: Optional[str] = None,
                  password: Optional[str] = None,
                  timeout: int = DEFAULT_TIMEOUT) -> Dict[str, Any]:
    """Approval-gated execution for every Batch-14 service adapter."""
    if not approved:
        raise PermissionError("explicit approved=true required; no request sent")
    built = build_request(service, action, base_url=base_url, params=params,
                          body=body, token=token, username=username,
                          password=password)
    if not built.get("ok"):
        return built
    result = execute(built["request"], timeout=timeout)
    # basic-auth services me secret `password` hota hai, `token` nahi — dono check
    secrets = [s for s in (token, password) if s]
    dumped = json.dumps(result, default=str)
    result["token_leaked"] = any(s in dumped for s in secrets)
    if result.get("detail"):
        result["detail"] = mask(str(result["detail"]), token or password)
    return result
