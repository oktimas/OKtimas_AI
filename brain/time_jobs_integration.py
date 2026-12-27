"""Time tracking and job-board APIs for OKTIMAS — rows #620–#624.

Clean-room native REST clients (httpx):

| Row | Platform | Base URL | Auth |
|---|---|---|---|
| 620 | Toggl | https://api.toggl.com/api/v9 | Basic (api token : ``api_token``) |
| 621 | Clockify | https://api.clockify.me/api/v1 | ``X-Api-Key`` header |
| 622 | Harvest | https://api.harvestapp.com/v2 | Bearer + ``Harvest-Account-Id`` |
| 623 | Greenhouse | https://boards-api.greenhouse.io/v1 | none (public boards) |
| 624 | Lever | https://api.lever.co/v0 | none (public postings) |

Read-only GET calls. Tokens only from env:
``TOGGL_API_TOKEN``, ``CLOCKIFY_API_KEY``, ``HARVEST_ACCESS_TOKEN`` +
``HARVEST_ACCOUNT_ID``, ``GREENHOUSE_BOARD_TOKEN``, ``LEVER_SITE``.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Mapping
from urllib.parse import quote, urlencode

_logger = logging.getLogger("oktimas.time_jobs")

_BASES = {
    "toggl": "https://api.toggl.com/api/v9",
    "clockify": "https://api.clockify.me/api/v1",
    "harvest": "https://api.harvestapp.com/v2",
    "greenhouse": "https://boards-api.greenhouse.io/v1",
    "lever": "https://api.lever.co/v0",
}
_REPOS = {
    "toggl": "https://github.com/toggl/toggl_api_docs",
    "clockify": "https://github.com/clockify/clockify-api",
    "harvest": "https://github.com/harvestapi",
    "greenhouse": "https://github.com/greenhouse",
    "lever": "https://github.com/lever",
}


def _httpx() -> Any | None:
    try:
        import httpx  # type: ignore
        return httpx
    except Exception:  # pragma: no cover
        return None


def is_time_jobs_available() -> bool:
    return _httpx() is not None


def time_jobs_build_request(platform: str, path: str = "", *,
                            params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    name = str(platform or "").strip().lower()
    base = _BASES.get(name)
    if not base:
        return {"ok": False, "error": f"unknown platform {platform!r}; valid: {sorted(_BASES)}"}
    p = str(path or "").strip()
    url = base + (p if not p or p.startswith("/") else "/" + p)
    query = {k: v for k, v in dict(params or {}).items() if v not in (None, "")}
    if query:
        url += ("&" if "?" in url else "?") + urlencode(query)
    headers: dict[str, str] = {"Accept": "application/json", "User-Agent": "OKTIMAS/1.0"}
    auth = None
    if name == "toggl":
        token = (os.getenv("TOGGL_API_TOKEN") or "").strip()
        if not token:
            return {"ok": False, "error": "missing credentials: set TOGGL_API_TOKEN"}
        auth = {"username": token, "password": "api_token"}
    elif name == "clockify":
        key = (os.getenv("CLOCKIFY_API_KEY") or "").strip()
        if not key:
            return {"ok": False, "error": "missing credentials: set CLOCKIFY_API_KEY"}
        headers["X-Api-Key"] = key
    elif name == "harvest":
        token = (os.getenv("HARVEST_ACCESS_TOKEN") or "").strip()
        account = (os.getenv("HARVEST_ACCOUNT_ID") or "").strip()
        if not token or not account:
            return {"ok": False, "error": "missing credentials: set HARVEST_ACCESS_TOKEN and HARVEST_ACCOUNT_ID"}
        headers["Authorization"] = f"Bearer {token}"
        headers["Harvest-Account-Id"] = account
    return {"ok": True, "platform": name, "url": url, "headers": headers, "auth": auth}


def _call(platform: str, path: str = "", *, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    httpx = _httpx()
    if httpx is None:
        return {"ok": False, "error": "httpx not installed"}
    built = time_jobs_build_request(platform, path, params=params)
    if not built.get("ok"):
        return built
    auth = built.get("auth")
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(built["url"], headers=built["headers"],
                                  auth=(auth["username"], auth["password"]) if auth else None)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        data: Any = response.json()
    except Exception:
        data = {"raw": response.text[:2000]}
    out: dict[str, Any] = {"ok": response.is_success, "status": response.status_code,
                           "platform": built["platform"], "data": data}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


# Toggl (#620)
def toggl_me() -> dict[str, Any]:
    return _call("toggl", "/me")


def toggl_workspaces() -> dict[str, Any]:
    return _call("toggl", "/workspaces")


def toggl_projects(workspace_id: str) -> dict[str, Any]:
    workspace_id = str(workspace_id or "").strip()
    if not workspace_id:
        return {"ok": False, "error": "workspace_id is required"}
    return _call("toggl", f"/workspaces/{workspace_id}/projects")


# Clockify (#621)
def clockify_user() -> dict[str, Any]:
    return _call("clockify", "/user")


def clockify_workspaces() -> dict[str, Any]:
    return _call("clockify", "/workspaces")


def clockify_projects(workspace_id: str) -> dict[str, Any]:
    workspace_id = str(workspace_id or "").strip()
    if not workspace_id:
        return {"ok": False, "error": "workspace_id is required"}
    return _call("clockify", f"/workspaces/{workspace_id}/projects")


# Harvest (#622)
def harvest_me() -> dict[str, Any]:
    return _call("harvest", "/users/me")


def harvest_projects() -> dict[str, Any]:
    return _call("harvest", "/projects")


def harvest_time_entries(from_date: str = "", to_date: str = "") -> dict[str, Any]:
    params: dict[str, Any] = {}
    if from_date:
        params["from"] = str(from_date)
    if to_date:
        params["to"] = str(to_date)
    return _call("harvest", "/time_entries", params=params)


# Greenhouse (#623)
def greenhouse_jobs(board_token: str = "") -> dict[str, Any]:
    token = (str(board_token or "") or os.getenv("GREENHOUSE_BOARD_TOKEN") or "").strip()
    if not token:
        return {"ok": False, "error": "board_token is required (arg or GREENHOUSE_BOARD_TOKEN)"}
    return _call("greenhouse", f"/boards/{quote(token)}/jobs", params={"content": "true"})


def greenhouse_job(board_token: str, job_id: str) -> dict[str, Any]:
    token = (str(board_token or "") or os.getenv("GREENHOUSE_BOARD_TOKEN") or "").strip()
    job_id = str(job_id or "").strip()
    if not token or not job_id:
        return {"ok": False, "error": "board_token and job_id are required"}
    return _call("greenhouse", f"/boards/{quote(token)}/jobs/{quote(job_id)}")


# Lever (#624)
def lever_postings(site: str = "", limit: int = 20) -> dict[str, Any]:
    site = (str(site or "") or os.getenv("LEVER_SITE") or "").strip()
    if not site:
        return {"ok": False, "error": "site is required (arg or LEVER_SITE)"}
    return _call("lever", f"/postings/{quote(site)}",
                 params={"mode": "json", "limit": int(limit or 20)})


def time_jobs_get_info() -> dict[str, Any]:
    return {
        "name": "Time tracking / job board APIs (Toggl, Clockify, Harvest, Greenhouse, Lever)",
        "apis": dict(_BASES),
        "repos": dict(_REPOS),
        "license": "clean-room native clients (public REST APIs)",
        "available": is_time_jobs_available(),
        "env_optional": ["TOGGL_API_TOKEN", "CLOCKIFY_API_KEY", "HARVEST_ACCESS_TOKEN",
                         "HARVEST_ACCOUNT_ID", "GREENHOUSE_BOARD_TOKEN", "LEVER_SITE"],
        "capabilities": [
            "is_time_jobs_available", "time_jobs_build_request",
            "toggl_me", "toggl_workspaces", "toggl_projects",
            "clockify_user", "clockify_workspaces", "clockify_projects",
            "harvest_me", "harvest_projects", "harvest_time_entries",
            "greenhouse_jobs", "greenhouse_job",
            "lever_postings",
        ],
    }


__all__ = [
    "is_time_jobs_available", "time_jobs_build_request",
    "toggl_me", "toggl_workspaces", "toggl_projects",
    "clockify_user", "clockify_workspaces", "clockify_projects",
    "harvest_me", "harvest_projects", "harvest_time_entries",
    "greenhouse_jobs", "greenhouse_job",
    "lever_postings",
    "time_jobs_get_info",
]
