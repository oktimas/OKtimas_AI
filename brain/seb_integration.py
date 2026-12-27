"""Safe Exam Browser — config format (600-list #589/#590).

Upstreams: https://github.com/SafeExamBrowser/seb-win-refactoring (MPL-2.0) and
seb-mac. Verified via GitHub API 2026-12-10. No code is copied; this module
independently parses the public SEB config **XML plist** (stdlib plistlib).

Ops (offline, deterministic)
    parse_config(payload)   .seb plist (bytes or text) -> safe summary
    info()

Safety
    * The browser exam key / config key VALUES are never echoed — only whether a
      key is present. Exam keys are secrets.
"""

from __future__ import annotations

import plistlib
import re
from typing import Any, Dict

REPO = "https://github.com/SafeExamBrowser/seb-win-refactoring"
LICENSE = "MPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MPL-2.0 (2026-12-10); independent parser"
MAX_BYTES = 5_000_000
SECRET_KEYS = ("browserExamKey", "configKey", "browserViewModeKey")


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_config(payload: Any) -> Dict[str, Any]:
    """Parse a Safe Exam Browser config plist (offline)."""
    data: bytes
    if isinstance(payload, str):
        data = payload.encode("utf-8", "replace")
    elif isinstance(payload, (bytes, bytearray)):
        data = bytes(payload)
    else:
        return {"ok": False, "error": "payload must be str or bytes"}
    if len(data) > MAX_BYTES:
        return {"ok": False, "error": f"payload too large (> {MAX_BYTES} bytes)"}
    try:
        parsed = plistlib.loads(data)
    except Exception as exc:
        return {"ok": False, "error": f"invalid plist: {exc}"}
    if not isinstance(parsed, dict):
        return {"ok": False, "error": "plist root must be a dict"}
    settings = parsed.get("originatorVersion")
    urls = []
    start_url = parsed.get("startURL")
    if isinstance(start_url, str):
        urls.append(start_url)
    for extra in parsed.get("additionalResources") or []:
        if isinstance(extra, str):
            urls.append(extra)
    return {
        "ok": True,
        "start_url": _text(start_url, 400),
        "allow_quit": bool(parsed.get("allowQuit", True)),
        "url_filter_enabled": bool(parsed.get("URLFilterEnable", False)),
        "url_filter_rules": len(parsed.get("URLFilterRules") or []),
        "quit_password_required": bool(parsed.get("quitURLConfirm", False)),
        "has_browser_exam_key": bool(parsed.get("browserExamKey")),
        "has_config_key": bool(parsed.get("configKey")),
        "resources": len(urls),
        "originator_version": _text(settings, 40),
        "keys_total": len(parsed),
        # secrets are deliberately NOT included
    }


def info() -> Dict[str, Any]:
    return {
        "numbers": [589, 590],
        "name": "Safe Exam Browser (config)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_config", "info"],
        "native_tools": ["seb_config", "seb_info"],
        "note": "independent plist parser; exam/config keys never echoed",
    }


def tool_config(payload: Any) -> Dict[str, Any]:
    return parse_config(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "SECRET_KEYS", "parse_config", "info",
           "tool_config", "tool_info"]
