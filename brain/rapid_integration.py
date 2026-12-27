"""RAPID — river routing namelist (600-list #307).

Upstream: https://github.com/c-h-david/rapid
License: **NOASSERTION on GitHub API** (custom RAPID license in-tree; the project
is public). Verified 2026-12-18. No Fortran code is copied; this module
independently parses the public RAPID **namelist input** (`rapid_namelist`).

Ops (offline, deterministic)
    parse_namelist(text)   &GROUP key=value /  -> groups + settings
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/c-h-david/rapid"
LICENSE = "NOASSERTION (custom RAPID license in-tree)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-18; independent parser"
MAX_TEXT = 1_000_000


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _smart(value: str):
    v = value.strip().strip(",")
    if v.startswith("'") and v.endswith("'") and len(v) >= 2:
        return v[1:-1]
    try:
        if "." in v or "e" in v.lower():
            return float(v)
        return int(v)
    except Exception:
        return v


def parse_namelist(payload: str) -> Dict[str, Any]:
    """Parse a RAPID namelist input (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"file too large (> {MAX_TEXT} bytes)"}
    text = payload.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.split("!")[0] for line in text.split("\n"))
    groups: Dict[str, Dict[str, Any]] = {}
    warnings: List[str] = []
    current_group = ""
    params: Dict[str, Any] = {}
    current_key = ""

    def _flush_group() -> None:
        nonlocal current_group, params, current_key
        if current_group:
            groups[current_group] = params
        current_group, params, current_key = "", {}, ""

    def _consume_line(piece: str) -> None:
        nonlocal current_key
        piece = piece.strip()
        if not piece:
            return
        if "=" in piece:
            key, _, value = piece.partition("=")
            current_key = _text(key, 60).lower()
            params[current_key] = _smart(value)
        elif current_key:
            prev = params.get(current_key)
            if isinstance(prev, list):
                prev.append(_smart(piece))
            else:
                params[current_key] = [prev, _smart(piece)]

    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("&"):
            _flush_group()
            head = line[1:]
            if "/" in head:
                name, _, _rest = head.partition("/")
                current_group = _text(name, 60).lower()
                _flush_group()
                continue
            current_group = _text(head, 60).lower()
            continue
        if line == "/" or line.endswith("/"):
            ended = line[:-1] if line.endswith("/") else line
            if ended:
                protected = re.sub(r"'[^']*'", lambda m: m.group(0).replace(",", "\x00"), ended)
                for chunk in protected.split(","):
                    _consume_line(chunk.replace("\x00", ","))
            _flush_group()
            continue
        if current_group:
            protected = re.sub(r"'[^']*'", lambda m: m.group(0).replace(",", "\x00"), line)
            for chunk in protected.split(","):
                _consume_line(chunk.replace("\x00", ","))
        else:
            warnings.append(f"text outside namelist: {line[:60]}")
    _flush_group()
    if not groups:
        return {"ok": False, "error": "no namelist groups found"}
    all_keys = sorted({key for params in groups.values() for key in params})
    return {"ok": True, "groups": groups, "group_count": len(groups),
            "keys": all_keys, "warnings": warnings[:10]}


def info() -> Dict[str, Any]:
    return {
        "number": 307,
        "name": "RAPID (namelist)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_namelist", "info"],
        "native_tools": ["rapid_namelist", "rapid_info"],
        "note": "independent namelist parser; no Fortran code copied",
    }


def tool_namelist(payload: str) -> Dict[str, Any]:
    return parse_namelist(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_namelist", "info",
           "tool_namelist", "tool_info"]
