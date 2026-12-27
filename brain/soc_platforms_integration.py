"""SOC platforms integration for OKTIMAS — MISP, OpenCTI, Yeti, TheHive, Shuffle.

Clean-room native REST/GraphQL clients (no upstream code copied).

Platform API facts (public documentation):
* MISP      : REST. ``Authorization: <API key>`` header.
  * GET  /servers/getVersion
  * POST /attributes/restSearch   JSON body {"returnFormat":"json", ...}
  * POST /events/restSearch       JSON body {"returnFormat":"json", ...}
  * GET  /events/view/{eventId}
  * POST /events/add              (write gate)
* OpenCTI   : GraphQL — POST ``/graphql`` with ``Authorization: Bearer <token>``.
  * query { me { id name } }
  * generic ``opencti_graphql(query, variables)``
* Yeti      : REST ``/api/...``. Both ``Authorization: Bearer <key>`` and
  ``X-API-KEY: <key>`` headers bheje jate hain (version-independent).
  * GET /api/observables , GET /api/entities , GET /api/tasks
* TheHive   : REST ``/api/v1/...``. ``Authorization: Bearer <api key>``.
  * GET /api/v1/status
  * GET /api/v1/alert  /  GET /api/v1/case  (list; TheHive 4 style)
  * POST /api/v1/alert  (write gate)
* Shuffle   : REST ``/api/v1/...``. ``Authorization: Bearer <api key>``.
  * GET /api/v1/workflows
  * POST /api/v1/workflows/{id}/run  (write gate — executes automation)

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``SOC_ENV=sandbox``). Production double-gated:
  ``SOC_ENV=production`` + ``SOC_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/DELETE + Shuffle run) require ``SOC_ALLOW_WRITE=1``.
* Keys only from env: ``MISP_URL``/``MISP_API_KEY``, ``OPENCTI_URL``/``OPENCTI_API_KEY``,
  ``YETI_URL``/``YETI_API_KEY``, ``THEHIVE_URL``/``THEHIVE_API_KEY``,
  ``SHUFFLE_URL``/``SHUFFLE_API_KEY``; never logged.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.soc")

_PLATFORMS = {
    "misp": {"url": "MISP_URL", "key": "MISP_API_KEY",
             "repo": "https://github.com/MISP/MISP", "license": "AGPL-3.0",
             "desc": "MISP threat intelligence platform"},
    "opencti": {"url": "OPENCTI_URL", "key": "OPENCTI_API_KEY",
                "repo": "https://github.com/OpenCTI-Platform/opencti", "license": "GPL-3.0",
                "desc": "OpenCTI threat intelligence platform (GraphQL)"},
    "yeti": {"url": "YETI_URL", "key": "YETI_API_KEY",
             "repo": "https://github.com/yeti-platform/yeti", "license": "Apache-2.0",
             "desc": "Yeti threat intelligence repository"},
    "thehive": {"url": "THEHIVE_URL", "key": "THEHIVE_API_KEY",
                "repo": "https://github.com/TheHive-Project/TheHive", "license": "AGPL-3.0",
                "desc": "TheHive SOC platform"},
    "shuffle": {"url": "SHUFFLE_URL", "key": "SHUFFLE_API_KEY",
                "repo": "https://github.com/Shuffle/Shuffle", "license": "AGPL-3.0",
                "desc": "Shuffle SOAR"},
}


# --------------------------------------------------------------------------- #
# availability / env
# --------------------------------------------------------------------------- #
def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_soc_available() -> bool:
    return _httpx() is not None


def _env_state(platform: str, require_write: bool = False) -> dict[str, Any]:
    platform = str(platform or "").strip().lower()
    spec = _PLATFORMS.get(platform)
    if not spec:
        return {"ok": False, "error": f"unknown platform {platform!r}; valid: {sorted(_PLATFORMS)}"}
    env = (os.getenv("SOC_ENV") or "sandbox").strip().lower()
    base = (os.getenv(spec["url"]) or "").strip().rstrip("/")
    key = (os.getenv(spec["key"]) or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "SOC_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base or not key:
        return {"ok": False, "env": env,
                "error": f"missing credentials: set {spec['url']} and {spec['key']}"}
    if env == "production" and os.getenv("SOC_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production SOC platform refused: set SOC_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("SOC_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set SOC_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "platform": platform, "base": base, "api_key": key}


def soc_config_summary() -> dict[str, Any]:
    env = (os.getenv("SOC_ENV") or "sandbox").strip().lower()
    rows = []
    for name, spec in _PLATFORMS.items():
        state = _env_state(name)
        rows.append({"platform": name, "ready": bool(state.get("ok")),
                     "url_present": bool(os.getenv(spec["url"])),
                     "api_key_present": bool(os.getenv(spec["key"]))})
    return {"env": env, "platforms": rows,
            "live_gate": "SOC_ENV=production + SOC_ALLOW_LIVE=1",
            "write_gate": "SOC_ALLOW_WRITE=1"}


# --------------------------------------------------------------------------- #
# pure request builder (offline-testable)
# --------------------------------------------------------------------------- #
def soc_build_request(platform: str, method: str, path: str, *, body: Any = None,
                      params: Mapping[str, Any] | None = None,
                      require_write: bool = False) -> dict[str, Any]:
    """Build URL + headers + body for a platform call (no network)."""
    state = _env_state(platform, require_write=require_write)
    if not state.get("ok"):
        return dict(state)
    name = state["platform"]
    method = str(method or "GET").upper()
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not path.startswith("/"):
        path = "/" + path
    url = state["base"] + path
    if params:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        if clean:
            from urllib.parse import urlencode
            url += ("&" if "?" in url else "?") + urlencode(clean)
    headers: dict[str, str] = {"Accept": "application/json"}
    if name == "opencti":
        headers["Content-Type"] = "application/json"
        headers["Authorization"] = f"Bearer {state['api_key']}"
    elif name == "misp":
        headers["Authorization"] = state["api_key"]
        headers["Content-Type"] = "application/json"
    elif name == "yeti":
        headers["Authorization"] = f"Bearer {state['api_key']}"
        headers["X-API-KEY"] = state["api_key"]
        headers["Content-Type"] = "application/json"
    else:  # thehive, shuffle
        headers["Authorization"] = f"Bearer {state['api_key']}"
        headers["Content-Type"] = "application/json"
    payload = None
    if body is not None:
        payload = body if isinstance(body, str) else json.dumps(body, separators=(",", ":"))
    return {"ok": True, "platform": name, "method": method, "url": url,
            "headers": headers, "body": payload, "env": state["env"]}


def _call(platform: str, method: str, path: str, *, body: Any = None,
          params: Mapping[str, Any] | None = None,
          require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = soc_build_request(platform, method, path, body=body, params=params,
                              require_write=require_write)
    if not built.get("ok"):
        return built
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(built["method"], built["url"],
                                      headers=built["headers"],
                                      content=built["body"].encode("utf-8") if built["body"] else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "platform": built["platform"], "env": built["env"],
                           "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# MISP
# --------------------------------------------------------------------------- #
def misp_version() -> dict[str, Any]:
    return _call("misp", "GET", "/servers/getVersion")


def misp_search_attributes(value: str = "", type: str = "", limit: int = 50,
                           to_ids: bool | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {"returnFormat": "json", "limit": int(limit or 50)}
    if value:
        body["value"] = str(value)
    if type:
        body["type"] = str(type)
    if to_ids is not None:
        body["to_ids"] = bool(to_ids)
    return _call("misp", "POST", "/attributes/restSearch", body=body)


def misp_search_events(value: str = "", limit: int = 50, tags: str = "") -> dict[str, Any]:
    body: dict[str, Any] = {"returnFormat": "json", "limit": int(limit or 50)}
    if value:
        body["value"] = str(value)
    if tags:
        body["tags"] = [t.strip() for t in str(tags).split(",") if t.strip()]
    return _call("misp", "POST", "/events/restSearch", body=body)


def misp_get_event(event_id: str) -> dict[str, Any]:
    event_id = str(event_id or "").strip()
    if not event_id:
        return {"ok": False, "error": "event_id is required"}
    return _call("misp", "GET", f"/events/view/{event_id}")


def misp_add_event(event: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(event, Mapping):
        return {"ok": False, "error": "event must be a mapping"}
    return _call("misp", "POST", "/events/add", body=dict(event), require_write=True)


# --------------------------------------------------------------------------- #
# OpenCTI (GraphQL)
# --------------------------------------------------------------------------- #
def opencti_graphql(query: str, variables: Mapping[str, Any] | None = None,
                    require_write: bool = False) -> dict[str, Any]:
    query = str(query or "").strip()
    if not query:
        return {"ok": False, "error": "query is required"}
    body: dict[str, Any] = {"query": query}
    if variables:
        body["variables"] = dict(variables)
    return _call("opencti", "POST", "/graphql", body=body, require_write=require_write)


def opencti_me() -> dict[str, Any]:
    return opencti_graphql("query { me { id name } }")


# --------------------------------------------------------------------------- #
# Yeti
# --------------------------------------------------------------------------- #
def yeti_list_observables(limit: int = 50) -> dict[str, Any]:
    return _call("yeti", "GET", "/api/observables", params={"count": int(limit or 50)})


def yeti_list_entities(limit: int = 50) -> dict[str, Any]:
    return _call("yeti", "GET", "/api/entities", params={"count": int(limit or 50)})


def yeti_list_tasks(limit: int = 50) -> dict[str, Any]:
    return _call("yeti", "GET", "/api/tasks", params={"count": int(limit or 50)})


# --------------------------------------------------------------------------- #
# TheHive
# --------------------------------------------------------------------------- #
def thehive_status() -> dict[str, Any]:
    return _call("thehive", "GET", "/api/v1/status")


def thehive_list_alerts(limit: int = 50) -> dict[str, Any]:
    return _call("thehive", "GET", "/api/v1/alert", params={"range": f"0-{int(limit or 50) - 1}"})


def thehive_list_cases(limit: int = 50) -> dict[str, Any]:
    return _call("thehive", "GET", "/api/v1/case", params={"range": f"0-{int(limit or 50) - 1}"})


def thehive_create_alert(alert: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(alert, Mapping):
        return {"ok": False, "error": "alert must be a mapping"}
    return _call("thehive", "POST", "/api/v1/alert", body=dict(alert), require_write=True)


# --------------------------------------------------------------------------- #
# Shuffle
# --------------------------------------------------------------------------- #
def shuffle_list_workflows(limit: int = 50) -> dict[str, Any]:
    return _call("shuffle", "GET", "/api/v1/workflows", params={"limit": int(limit or 50)})


def shuffle_get_workflow(workflow_id: str) -> dict[str, Any]:
    workflow_id = str(workflow_id or "").strip()
    if not workflow_id:
        return {"ok": False, "error": "workflow_id is required"}
    return _call("shuffle", "GET", f"/api/v1/workflows/{workflow_id}")


def shuffle_run_workflow(workflow_id: str, payload: Any = None) -> dict[str, Any]:
    workflow_id = str(workflow_id or "").strip()
    if not workflow_id:
        return {"ok": False, "error": "workflow_id is required"}
    body = payload if isinstance(payload, Mapping) else {"value": payload if payload is not None else {}}
    return _call("shuffle", "POST", f"/api/v1/workflows/{workflow_id}/run",
                 body=dict(body), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def soc_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS SOC platforms",
        "platforms": {name: {"repo": spec["repo"], "license": spec["license"],
                             "desc": spec["desc"]} for name, spec in _PLATFORMS.items()},
        "license": "clean-room clients (no upstream code copied)",
        "available": is_soc_available(),
        "default_env": "sandbox",
        "live_gate": "SOC_ENV=production + SOC_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "SOC_ALLOW_WRITE=1",
        "capabilities": [
            "is_soc_available",
            "soc_config_summary",
            "soc_build_request",
            "misp_version",
            "misp_search_attributes",
            "misp_search_events",
            "misp_get_event",
            "misp_add_event",
            "opencti_graphql",
            "opencti_me",
            "yeti_list_observables",
            "yeti_list_entities",
            "yeti_list_tasks",
            "thehive_status",
            "thehive_list_alerts",
            "thehive_list_cases",
            "thehive_create_alert",
            "shuffle_list_workflows",
            "shuffle_get_workflow",
            "shuffle_run_workflow",
        ],
    }


__all__ = [
    "is_soc_available",
    "soc_get_info",
    "soc_config_summary",
    "soc_build_request",
    "misp_version",
    "misp_search_attributes",
    "misp_search_events",
    "misp_get_event",
    "misp_add_event",
    "opencti_graphql",
    "opencti_me",
    "yeti_list_observables",
    "yeti_list_entities",
    "yeti_list_tasks",
    "thehive_status",
    "thehive_list_alerts",
    "thehive_list_cases",
    "thehive_create_alert",
    "shuffle_list_workflows",
    "shuffle_get_workflow",
    "shuffle_run_workflow",
]
