"""Project management / helpdesk platforms for OKTIMAS — rows #584–#592.

Clean-room native REST clients (no upstream code copied):

| Row | Platform | Auth | Example endpoints |
|---|---|---|---|
| 584 | Redmine | ``X-Redmine-API-Key`` header | ``/issues.json``, ``/issues/{id}.json``, ``/projects.json``, ``/users/current.json`` |
| 585 | OpenProject | HTTP Basic ``apikey:<key>`` | ``/api/v3/projects``, ``/api/v3/work_packages`` |
| 586 | Taiga | ``Authorization: Bearer`` | ``/api/v1/projects``, ``/api/v1/user`` |
| 587 | Wekan | ``Authorization: Bearer`` | ``/api/boards``, ``/api/users/me`` |
| 589 | Kanboard | JSON-RPC ``/jsonrpc.php`` (Basic user:token) | methods: ``getAllProjects``, ``getBoard`` |
| 592 | Zammad | ``Authorization: Token token=<key>`` | ``/api/v1/tickets``, ``/api/v1/users/me`` |

Safety
------
* Import never blocked; missing httpx => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Sandbox default (``PM_ENV=sandbox``). Production double-gated:
  ``PM_ENV=production`` + ``PM_ALLOW_LIVE=1`` (Tier 3).
* Write calls (POST/PUT/DELETE) require ``PM_ALLOW_WRITE=1``.
* Secrets only from env; never logged.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.pm")

_PLATFORMS = {
    "redmine": {"url_env": "REDMINE_URL", "key_env": "REDMINE_API_KEY",
                "repo": "https://github.com/redmine/redmine", "license": "GPL-2.0"},
    "openproject": {"url_env": "OPENPROJECT_URL", "key_env": "OPENPROJECT_API_KEY",
                    "repo": "https://github.com/opf/openproject", "license": "GPL-3.0"},
    "taiga": {"url_env": "TAIGA_URL", "key_env": "TAIGA_AUTH_TOKEN",
              "repo": "https://github.com/taigaio/taiga-back", "license": "AGPL-3.0"},
    "wekan": {"url_env": "WEKAN_URL", "key_env": "WEKAN_API_TOKEN",
              "repo": "https://github.com/wekan/wekan", "license": "MIT"},
    "kanboard": {"url_env": "KANBOARD_URL", "key_env": "KANBOARD_API_TOKEN",
                 "repo": "https://github.com/kanboard/kanboard", "license": "MIT"},
    "zammad": {"url_env": "ZAMMAD_URL", "key_env": "ZAMMAD_API_TOKEN",
               "repo": "https://github.com/zammad/zammad", "license": "AGPL-3.0"},
}


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_pm_available() -> bool:
    return _httpx() is not None


def _env_state(platform: str, require_write: bool = False) -> dict[str, Any]:
    platform = str(platform or "").strip().lower()
    spec = _PLATFORMS.get(platform)
    if not spec:
        return {"ok": False, "error": f"unknown platform {platform!r}; valid: {sorted(_PLATFORMS)}"}
    env = (os.getenv("PM_ENV") or "sandbox").strip().lower()
    base = (os.getenv(spec["url_env"]) or "").strip().rstrip("/")
    key = (os.getenv(spec["key_env"]) or "").strip()
    if env not in ("sandbox", "production"):
        return {"ok": False, "env": env,
                "error": "PM_ENV must be 'sandbox' or 'production', got %r" % env}
    if not base or not key:
        return {"ok": False, "env": env,
                "error": f"missing credentials: set {spec['url_env']} and {spec['key_env']}"}
    if env == "production" and os.getenv("PM_ALLOW_LIVE") != "1":
        return {"ok": False, "env": env, "tier": 3,
                "error": "production PM platform refused: set PM_ALLOW_LIVE=1 (Tier 3)"}
    if require_write and os.getenv("PM_ALLOW_WRITE") != "1":
        return {"ok": False, "env": env,
                "error": "write refused: set PM_ALLOW_WRITE=1"}
    return {"ok": True, "env": env, "platform": platform, "base": base, "key": key}


def pm_config_summary() -> dict[str, Any]:
    env = (os.getenv("PM_ENV") or "sandbox").strip().lower()
    rows = []
    for name in _PLATFORMS:
        state = _env_state(name)
        rows.append({"platform": name, "ready": bool(state.get("ok"))})
    return {"env": env, "platforms": rows,
            "live_gate": "PM_ENV=production + PM_ALLOW_LIVE=1",
            "write_gate": "PM_ALLOW_WRITE=1"}


def pm_build_request(platform: str, method: str, path: str, *, body: Any = None,
                     params: Mapping[str, Any] | None = None,
                     require_write: bool = False) -> dict[str, Any]:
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
    auth: dict[str, str] | None = None
    if name == "redmine":
        headers["X-Redmine-API-Key"] = state["key"]
    elif name == "openproject":
        auth = {"username": "apikey", "password": state["key"]}
    elif name == "zammad":
        headers["Authorization"] = f"Token token={state['key']}"
    elif name == "kanboard":
        auth = {"username": (os.getenv("KANBOARD_USERNAME") or "jsonrpc").strip(),
                "password": state["key"]}
    else:  # taiga, wekan
        headers["Authorization"] = f"Bearer {state['key']}"
    payload = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = body if isinstance(body, str) else json.dumps(body, separators=(",", ":"))
    return {"ok": True, "platform": name, "method": method, "url": url,
            "headers": headers, "auth": auth, "body": payload, "env": state["env"]}


def _call(platform: str, method: str, path: str, *, body: Any = None,
          params: Mapping[str, Any] | None = None,
          require_write: bool = False) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = pm_build_request(platform, method, path, body=body, params=params,
                             require_write=require_write)
    if not built.get("ok"):
        return built
    auth = built.get("auth")
    try:
        with httpx.Client(timeout=30.0, follow_redirects=False) as client:
            response = client.request(built["method"], built["url"],
                                      headers=built["headers"],
                                      auth=(auth["username"], auth["password"]) if auth else None,
                                      content=built["body"].encode("utf-8") if built["body"] else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "platform": built["platform"], "env": built["env"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# --------------------------------------------------------------------------- #
# Redmine (#584)
# --------------------------------------------------------------------------- #
def redmine_list_issues(limit: int = 25, status_id: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {"limit": int(limit or 25)}
    if status_id:
        params["status_id"] = str(status_id)
    return _call("redmine", "GET", "/issues.json", params=params)


def redmine_get_issue(issue_id: str) -> dict[str, Any]:
    issue_id = str(issue_id or "").strip()
    if not issue_id:
        return {"ok": False, "error": "issue_id is required"}
    return _call("redmine", "GET", f"/issues/{issue_id}.json")


def redmine_list_projects() -> dict[str, Any]:
    return _call("redmine", "GET", "/projects.json")


def redmine_current_user() -> dict[str, Any]:
    return _call("redmine", "GET", "/users/current.json")


def redmine_create_issue(issue: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(issue, Mapping):
        return {"ok": False, "error": "issue must be a mapping"}
    return _call("redmine", "POST", "/issues.json", body={"issue": dict(issue)}, require_write=True)


# --------------------------------------------------------------------------- #
# OpenProject (#585)
# --------------------------------------------------------------------------- #
def openproject_list_projects() -> dict[str, Any]:
    return _call("openproject", "GET", "/api/v3/projects")


def openproject_list_work_packages(page_size: int = 20) -> dict[str, Any]:
    return _call("openproject", "GET", "/api/v3/work_packages",
                 params={"pageSize": int(page_size or 20)})


def openproject_get_work_package(work_package_id: str) -> dict[str, Any]:
    work_package_id = str(work_package_id or "").strip()
    if not work_package_id:
        return {"ok": False, "error": "work_package_id is required"}
    return _call("openproject", "GET", f"/api/v3/work_packages/{work_package_id}")


# --------------------------------------------------------------------------- #
# Taiga (#586)
# --------------------------------------------------------------------------- #
def taiga_list_projects() -> dict[str, Any]:
    return _call("taiga", "GET", "/api/v1/projects")


def taiga_current_user() -> dict[str, Any]:
    return _call("taiga", "GET", "/api/v1/user")


def taiga_list_user_stories(project_id: str = "") -> dict[str, Any]:
    params = {"project": str(project_id)} if project_id else None
    return _call("taiga", "GET", "/api/v1/userstories", params=params)


# --------------------------------------------------------------------------- #
# Wekan (#587)
# --------------------------------------------------------------------------- #
def wekan_list_boards() -> dict[str, Any]:
    return _call("wekan", "GET", "/api/boards")


def wekan_current_user() -> dict[str, Any]:
    return _call("wekan", "GET", "/api/users/me")


def wekan_list_lists(board_id: str) -> dict[str, Any]:
    board_id = str(board_id or "").strip()
    if not board_id:
        return {"ok": False, "error": "board_id is required"}
    return _call("wekan", "GET", f"/api/boards/{board_id}/lists")


# --------------------------------------------------------------------------- #
# Kanboard (#589) — JSON-RPC
# --------------------------------------------------------------------------- #
def kanboard_rpc(method: str, params: Mapping[str, Any] | None = None,
                 require_write: bool = False) -> dict[str, Any]:
    method = str(method or "").strip()
    if not method:
        return {"ok": False, "error": "method is required"}
    body = {"jsonrpc": "2.0", "method": method, "id": 1,
            "params": dict(params or {})}
    return _call("kanboard", "POST", "/jsonrpc.php", body=body, require_write=require_write)


def kanboard_list_projects() -> dict[str, Any]:
    return kanboard_rpc("getAllProjects")


def kanboard_get_board(project_id: int) -> dict[str, Any]:
    if not str(project_id or "").strip():
        return {"ok": False, "error": "project_id is required"}
    return kanboard_rpc("getBoard", {"project_id": int(project_id)})


# --------------------------------------------------------------------------- #
# Zammad (#592)
# --------------------------------------------------------------------------- #
def zammad_list_tickets(page: int = 1, per_page: int = 25) -> dict[str, Any]:
    return _call("zammad", "GET", "/api/v1/tickets",
                 params={"page": int(page or 1), "per_page": int(per_page or 25)})


def zammad_get_ticket(ticket_id: str) -> dict[str, Any]:
    ticket_id = str(ticket_id or "").strip()
    if not ticket_id:
        return {"ok": False, "error": "ticket_id is required"}
    return _call("zammad", "GET", f"/api/v1/tickets/{ticket_id}")


def zammad_current_user() -> dict[str, Any]:
    return _call("zammad", "GET", "/api/v1/users/me")


def zammad_create_ticket(ticket: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(ticket, Mapping):
        return {"ok": False, "error": "ticket must be a mapping"}
    return _call("zammad", "POST", "/api/v1/tickets", body=dict(ticket), require_write=True)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def pm_get_info() -> dict[str, Any]:
    return {
        "name": "OKTIMAS PM / helpdesk platforms",
        "platforms": {name: {"repo": spec["repo"], "license": spec["license"]}
                      for name, spec in _PLATFORMS.items()},
        "license": "clean-room clients (no upstream code copied)",
        "available": is_pm_available(),
        "default_env": "sandbox",
        "live_gate": "PM_ENV=production + PM_ALLOW_LIVE=1 (Tier 3)",
        "write_gate": "PM_ALLOW_WRITE=1",
        "capabilities": [
            "is_pm_available", "pm_config_summary", "pm_build_request",
            "redmine_list_issues", "redmine_get_issue", "redmine_list_projects",
            "redmine_current_user", "redmine_create_issue",
            "openproject_list_projects", "openproject_list_work_packages",
            "openproject_get_work_package",
            "taiga_list_projects", "taiga_current_user", "taiga_list_user_stories",
            "wekan_list_boards", "wekan_current_user", "wekan_list_lists",
            "kanboard_rpc", "kanboard_list_projects", "kanboard_get_board",
            "zammad_list_tickets", "zammad_get_ticket", "zammad_current_user",
            "zammad_create_ticket",
        ],
    }


__all__ = [
    "is_pm_available", "pm_get_info", "pm_config_summary", "pm_build_request",
    "redmine_list_issues", "redmine_get_issue", "redmine_list_projects",
    "redmine_current_user", "redmine_create_issue",
    "openproject_list_projects", "openproject_list_work_packages",
    "openproject_get_work_package",
    "taiga_list_projects", "taiga_current_user", "taiga_list_user_stories",
    "wekan_list_boards", "wekan_current_user", "wekan_list_lists",
    "kanboard_rpc", "kanboard_list_projects", "kanboard_get_board",
    "zammad_list_tickets", "zammad_get_ticket", "zammad_current_user",
    "zammad_create_ticket",
]
