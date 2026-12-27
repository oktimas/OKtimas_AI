"""FarmBot — device/sequence API, native OKTIMAS integration (repo #57).

Upstream: https://github.com/FarmBot/Farmbot-Web-App
License: **MIT** (verified via GitHub API 2026-12-07). Source is NOT vendored;
this module is a small, auditable API client written for OKTIMAS.

Ops (offline, deterministic)
    build_move(x, y, z, speed)          CeleryScript move_absolute step
    build_write_pin(pin, mode, value)   CeleryScript write_pin step
    build_wait(milliseconds)            CeleryScript wait step
    build_sequence(name, steps)         full sequence body + validation
    validate_sequence(sequence)         structure check with honest errors

Ops (network, opt-in)
    request(method, path, payload)      FarmBot REST call; token from env only

Safety
    * Network opt-in per call (``allow_network=True``); writes need ``approved=True``.
    * ``FARM_BOT_TOKEN`` env only — never logged or returned.
    * Only okhttp-free stdlib HTTPS; response size capped; errors structured.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional

REPO = "https://github.com/FarmBot/Farmbot-Web-App"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-07)"
DEFAULT_BASE = "https://my.farm.bot"
MAX_STEPS = 200
MAX_RESPONSE = 1_000_000

WRITE_METHODS = ("POST", "PUT", "PATCH", "DELETE")


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any, name: str, low: float, high: float) -> float:
    try:
        v = float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not low <= v <= high:
        raise ValueError(f"{name} must be within {low}..{high}")
    return v


def build_move(x: Any, y: Any, z: Any, speed: Any = 100) -> Dict[str, Any]:
    """Build a CeleryScript ``move_absolute`` step (offline)."""
    try:
        step = {
            "kind": "move_absolute",
            "args": {
                "location": {"kind": "coordinate", "args": {
                    "x": _num(x, "x", 0, 10_000),
                    "y": _num(y, "y", 0, 10_000),
                    "z": _num(z, "z", 0, 10_000),
                }},
                "offset": {"kind": "coordinate", "args": {"x": 0, "y": 0, "z": 0}},
                "speed": _num(speed, "speed", 1, 100),
            },
        }
        return {"ok": True, "step": step}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def build_write_pin(pin: Any, mode: Any = 0, value: Any = 1) -> Dict[str, Any]:
    """Build a CeleryScript ``write_pin`` step (offline)."""
    try:
        pin_no = int(pin)
        if not 0 <= pin_no <= 70:
            return {"ok": False, "error": "pin must be within 0..70"}
        mode_no = int(mode)
        if mode_no not in (0, 1):
            return {"ok": False, "error": "mode must be 0 (digital) or 1 (analog)"}
        step = {"kind": "write_pin", "args": {"pin_number": pin_no, "pin_mode": mode_no,
                                              "pin_value": int(value)}}
        return {"ok": True, "step": step}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def build_wait(milliseconds: Any) -> Dict[str, Any]:
    """Build a CeleryScript ``wait`` step (offline)."""
    try:
        ms = int(milliseconds)
    except Exception:
        return {"ok": False, "error": "milliseconds must be an integer"}
    if not 0 <= ms <= 3_600_000:
        return {"ok": False, "error": "milliseconds must be within 0..3600000"}
    return {"ok": True, "step": {"kind": "wait", "args": {"milliseconds": ms}}}


def validate_sequence(sequence: Any) -> Dict[str, Any]:
    """Validate a FarmBot sequence payload structure (offline)."""
    if not isinstance(sequence, dict):
        return {"ok": False, "error": "sequence must be a mapping"}
    name = _text(sequence.get("name"), 120)
    if not name:
        return {"ok": False, "error": "sequence needs a name"}
    body = sequence.get("body")
    if not isinstance(body, list):
        return {"ok": False, "error": "sequence body must be a list of steps"}
    if len(body) > MAX_STEPS:
        return {"ok": False, "error": f"too many steps (> {MAX_STEPS})"}
    for idx, step in enumerate(body):
        if not isinstance(step, dict):
            return {"ok": False, "error": f"step {idx} must be a mapping"}
        if not _text(step.get("kind"), 60):
            return {"ok": False, "error": f"step {idx} needs a kind"}
        if not isinstance(step.get("args", {}), dict):
            return {"ok": False, "error": f"step {idx} args must be a mapping"}
    return {"ok": True, "name": name, "steps": len(body)}


def build_sequence(name: Any, steps: Any, color: str = "gray") -> Dict[str, Any]:
    """Build and validate a FarmBot sequence from step payloads (offline)."""
    title = _text(name, 120)
    if not title:
        return {"ok": False, "error": "sequence name is required"}
    if not isinstance(steps, (list, tuple)):
        return {"ok": False, "error": "steps must be a list"}
    body: List[Dict[str, Any]] = []
    for idx, item in enumerate(steps):
        if not isinstance(item, dict):
            return {"ok": False, "error": f"step {idx} must be a mapping"}
        if "step" in item and isinstance(item["step"], dict):
            body.append(item["step"])
        elif "kind" in item:
            body.append(item)
        else:
            return {"ok": False, "error": f"step {idx} is not a CeleryScript step"}
    sequence = {"name": title, "color": _text(color, 30) or "gray", "body": body}
    check = validate_sequence(sequence)
    if not check["ok"]:
        return check
    return {"ok": True, "sequence": sequence, "steps": len(body)}


def _token() -> str:
    return os.getenv("FARM_BOT_TOKEN", "")


def request(method: str, path: str, payload: Optional[Dict[str, Any]] = None, *,
            base_url: str = DEFAULT_BASE, allow_network: bool = False,
            approved: bool = False, timeout: int = 20,
            opener: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Call the FarmBot REST API (network opt-in; writes need approval)."""
    verb = _text(method, 10).upper() or "GET"
    if verb not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
        return {"ok": False, "error": f"unsupported method: {verb}"}
    route = _text(path, 500)
    if not route.startswith("/"):
        return {"ok": False, "error": "path must start with /"}
    if not allow_network:
        return {"ok": False, "error": "network disabled: pass allow_network=True (user-approved) to call FarmBot"}
    if verb in WRITE_METHODS and approved is not True:
        return {"ok": False, "error": "write action needs approved=True (explicit user approval)"}
    token = _token()
    if not token:
        return {"ok": False, "error": "FARM_BOT_TOKEN is not set (env only; never logged)"}
    base = _text(base_url, 300).rstrip("/")
    if not base.startswith("https://"):
        return {"ok": False, "error": "FarmBot base_url must be https"}
    data = None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if payload is not None:
        try:
            data = json.dumps(payload).encode("utf-8")
        except Exception as exc:
            return {"ok": False, "error": f"payload not JSON-serialisable: {exc}"}
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(base + route, data=data, headers=headers, method=verb)
    try:
        call = opener or urllib.request.urlopen
        with call(req, timeout=timeout) as resp:
            raw = resp.read(MAX_RESPONSE + 1)
            status = getattr(resp, "status", 200)
        if len(raw) > MAX_RESPONSE:
            return {"ok": False, "error": "response too large"}
        body = raw.decode("utf-8", errors="replace")
        try:
            parsed: Any = json.loads(body) if body else None
        except Exception:
            parsed = _text(body, 2000)
        return {"ok": True, "status": status, "method": verb, "path": route,
                "result": parsed}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": f"HTTP {exc.code}: {_text(exc.reason, 200)}"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 57,
        "name": "FarmBot",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "network_policy": "GET: allow_network=True; writes: + approved=True; token env only",
        "env_optional": ["FARM_BOT_TOKEN"],
        "env_present": {"FARM_BOT_TOKEN": bool(_token())},
        "default_base": DEFAULT_BASE,
        "ops": ["build_move", "build_write_pin", "build_wait", "build_sequence",
                "validate_sequence", "request", "info"],
        "native_tools": ["farmbot_move", "farmbot_sequence", "farmbot_request", "farmbot_info"],
    }


def tool_move(x: Any, y: Any, z: Any, speed: Any = 100) -> Dict[str, Any]:
    return build_move(x, y, z, speed)


def tool_sequence(name: Any, steps: Any) -> Dict[str, Any]:
    return build_sequence(name, steps)


def tool_request(method: str, path: str, payload: Any = None,
                 allow_network: bool = False, approved: bool = False) -> Dict[str, Any]:
    return request(method, path, payload, allow_network=allow_network, approved=approved)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "build_move", "build_write_pin", "build_wait",
           "validate_sequence", "build_sequence", "request", "info",
           "tool_move", "tool_sequence", "tool_request", "tool_info"]
