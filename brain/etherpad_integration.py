"""Etherpad — collaborative pad API contract, native OKTIMAS integration (repo #204).

Upstream: https://github.com/ether/etherpad (Apache-2.0, verified via GitHub API
2026-12-10). Independent implementation of Etherpad's public HTTP API contract;
no upstream code is copied.

Ops (offline, deterministic)
    api_url(base, endpoint, params)     build API URL (apikey never included)
    parse_text_export(text)             plain pad export -> lines + stats
    pad_stats(text)                     lines / words / chars / headings
    info()

Safety
    * Fully offline; no server needed. Network calls are the caller's decision.
    * apikey is never accepted or returned.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List
from urllib.parse import urlencode

REPO = "https://github.com/ether/etherpad"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-10)"
ENDPOINTS = ("createPad", "getText", "setText", "appendText", "getHTML",
             "listPads", "listAllPads", "deletePad", "getRevisionsCount",
             "getPadID", "copyPad", "movePad", "getAuthorsOfPad", "getLastEdited")


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s[:limit]


def api_url(base: str, endpoint: str, params: Dict[str, Any] = None,
            api_version: str = "1.2.15") -> Dict[str, Any]:
    """Build an Etherpad API URL: {base}/api/{version}/{endpoint}?params."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    name = _text(endpoint, 60)
    if name not in ENDPOINTS:
        return {"ok": False, "error": f"endpoint must be one of {ENDPOINTS}"}
    version = _text(api_version, 20) or "1.2.15"
    if not re.match(r"^\d+\.\d+\.\d+$", version):
        return {"ok": False, "error": "api_version must look like 1.2.15"}
    safe: Dict[str, str] = {}
    for key, value in (params or {}).items():
        key_s = _text(key, 40)
        if key_s.casefold() == "apikey":
            return {"ok": False, "error": "apikey must never be passed here"}
        if value is None:
            continue
        safe[key_s] = _text(value, 300)
    url = f"{root}/api/{version}/{name}"
    if safe:
        url += "?" + urlencode(safe)
    return {"ok": True, "url": url, "endpoint": name,
            "params": sorted(safe), "apikey_excluded": True}


def parse_text_export(payload: str) -> Dict[str, Any]:
    """Parse a plain Etherpad text export into lines (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > 1_000_000:
        return {"ok": False, "error": "payload too large (> 1 MB)"}
    body = payload.replace("\r\n", "\n").replace("\r", "\n")
    # Etherpad text exports may end lines with a trailing '|' before attributes.
    lines = [line[:-1] if line.endswith("|") else line for line in body.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    return {"ok": True, "line_count": len(lines), "lines": [_text(l, 1000) for l in lines[:5000]]}


def pad_stats(payload: str) -> Dict[str, Any]:
    """Offline stats for pad text: lines, words, chars, headings, lists."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    text = _text(payload, 1_000_000)
    lines = text.split("\n")
    words = [w for w in re.split(r"\s+", text) if w]
    headings = sum(1 for line in lines if re.match(r"^\s*#{1,6}\s", line)
                   or re.match(r"^\s*={1,6}[^=]+={1,6}\s*$", line))
    bullets = sum(1 for line in lines if re.match(r"^\s*[-*+]\s", line))
    return {"ok": True, "lines": len(lines), "words": len(words),
            "characters": len(text), "headings": headings, "bullets": bullets}


def info() -> Dict[str, Any]:
    return {
        "number": 204,
        "name": "Etherpad",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["api_url", "parse_text_export", "pad_stats", "info"],
        "native_tools": ["pad_url", "pad_parse", "pad_stats", "pad_info"],
        "note": "independent API-contract implementation; Apache-2.0 code not copied",
    }


def tool_url(base: str, endpoint: str, params: Any = None) -> Dict[str, Any]:
    if params is not None and not isinstance(params, dict):
        return {"ok": False, "error": "params must be a mapping"}
    return api_url(base, endpoint, params)


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_text_export(payload)


def tool_stats(payload: str) -> Dict[str, Any]:
    return pad_stats(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "ENDPOINTS", "api_url", "parse_text_export",
           "pad_stats", "info", "tool_url", "tool_parse", "tool_stats", "tool_info"]
