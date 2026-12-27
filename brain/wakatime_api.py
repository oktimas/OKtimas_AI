# -*- coding: utf-8 -*-
"""WakaTime REST API v1 — shared spec (#7 wakatime-cli, #22 waka-readme, …).

Ek hi API, kai repos
    wakatime-cli, waka-readme aur (404 hone se pehle) waka-box — sab WakaTime
    API v1 par chalte hain. Spec ek jagah rakhi hai taake endpoints duplicate na
    hon; har adapter apna unique tool prefix banata hai.

Auth
    API key query param `api_key` me (headers me nahi). Key sirf param se aati
    hai; return/log me engine mask karta hai.

Safety
    GET default; POST `write: True` (heartbeats bhejna) plan me alag.
"""
from __future__ import annotations

from typing import Any, Dict

BASE = "https://api.wakatime.com/api/v1"


def endpoints() -> Dict[str, Dict[str, Any]]:
    return {
        "current_user": {"method": "GET", "path": "/users/current"},
        "summaries": {"method": "GET", "path": "/users/current/summaries"},
        "durations": {"method": "GET", "path": "/users/current/durations"},
        "heartbeats": {"method": "GET", "path": "/users/current/heartbeats"},
        "projects": {"method": "GET", "path": "/users/current/projects"},
        "goals": {"method": "GET", "path": "/users/current/goals"},
        "stats": {"method": "GET", "path": "/users/current/stats/{range}"},
        "send_heartbeats": {"method": "POST",
                            "path": "/users/current/heartbeats.bulk",
                            "write": True},
    }


def service(name: str, *, upstream: str, license: str, docs: str,
            base_url: str = BASE) -> Dict[str, Any]:
    return {
        "name": name,
        "upstream": upstream,
        "license": license,
        "docs": docs,
        "auth": "api_key_param",
        "auth_param": "api_key",
        "base_url": base_url,
        "endpoints": endpoints(),
    }
