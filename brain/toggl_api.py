# -*- coding: utf-8 -*-
"""Toggl API v9 surface — shared spec (used by #20 Toggl Desktop, #21 Toggl Button).

Kyun shared
    Toggl Desktop (BSD-3-Clause) aur Toggl Button (Apache-2.0) dono **ek hi**
    Toggl Track REST API v9 use karte hain. Is liye spec yahan ek jagah hai aur
    dono adapters usi se apna registry entry banate hain — duplicate code nahi,
    do alag tools names (taake agent jaan sake kaunsa repo kis kaam aaya).

Auth
    Toggl v9: HTTP Basic, username = API token, password = literal "api_token"
    (ya email + password agar user wahi use kare). Token sirf param se aata hai,
    return me mask hota hai (`repo_client_engine.mask`).

Safety
    GET default; POST/PATCH/DELETE `write: True` ke sath plan me alag dikhte
    hain; har call `approved=True` ke bagair `PermissionError`.
"""
from __future__ import annotations

from typing import Any, Dict

BASE = "https://api.toggl.com/api/v9"
PROBE_BASE = "https://api.track.toggl.com/api/v9"


def endpoints() -> Dict[str, Dict[str, Any]]:
    return {
        "me": {"method": "GET", "path": "/me"},
        "workspaces": {"method": "GET", "path": "/me/workspaces"},
        "current_entry": {"method": "GET", "path": "/me/time_entries/current"},
        "time_entries": {"method": "GET", "path": "/me/time_entries",
                         "query_defaults": {"start_date": "2026-12-01",
                                            "end_date": "2026-12-10"}},
        "workspace_projects": {"method": "GET",
                               "path": "/workspaces/{workspace_id}/projects"},
        "workspace_tags": {"method": "GET",
                           "path": "/workspaces/{workspace_id}/tags"},
        "workspace_clients": {"method": "GET",
                              "path": "/workspaces/{workspace_id}/clients"},
        "create_time_entry": {"method": "POST",
                              "path": "/workspaces/{workspace_id}/time_entries",
                              "write": True},
        "stop_time_entry": {"method": "PATCH",
                            "path": "/workspaces/{workspace_id}/time_entries/"
                                    "{time_entry_id}/stop",
                            "write": True},
        "delete_time_entry": {"method": "DELETE",
                              "path": "/workspaces/{workspace_id}/time_entries/"
                                      "{time_entry_id}",
                              "write": True},
    }


def service(name: str, *, upstream: str, license: str, docs: str,
            base_url: str = BASE) -> Dict[str, Any]:
    """Is repo ke liye Toggl v9 service spec (name unique rakho)."""
    return {
        "name": name,
        "upstream": upstream,
        "license": license,
        "docs": docs,
        "auth": "basic",
        "base_url": base_url,
        "endpoints": endpoints(),
    }
