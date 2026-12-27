"""Atomic Red Team — ATT&CK test definitions (600-list #495).

Upstream: https://github.com/redcanaryco/atomic-red-team (MIT, verified via
GitHub API 2026-12-10). No code or test text is copied; this module independently
parses the public ATR **YAML test definition** format.

Ops (offline, deterministic)
    parse_atomic(yaml_text)     one atomic test file -> technique + tests
    summary(tests)              platform/executor counts
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/redcanaryco/atomic-red-team"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_TEXT = 2_000_000
MAX_TESTS = 500


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_atomic(payload: str) -> Dict[str, Any]:
    """Parse one Atomic Red Team YAML test definition (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    try:
        import yaml  # type: ignore
    except Exception as exc:  # pragma: no cover
        return {"ok": False, "error": f"PyYAML missing: {exc}"}
    try:
        docs = list(yaml.safe_load_all(payload))
    except Exception as exc:
        return {"ok": False, "error": f"invalid YAML: {exc}"}
    doc = next((d for d in docs if isinstance(d, dict)), None)
    if not doc:
        return {"ok": False, "error": "no mapping document found"}
    technique = _text(doc.get("attack_technique"), 40)
    name = _text(doc.get("display_name"), 300)
    raw_tests = doc.get("atomic_tests") or []
    if not isinstance(raw_tests, list):
        return {"ok": False, "error": "atomic_tests must be a list"}
    tests: List[Dict[str, Any]] = []
    for item in raw_tests[:MAX_TESTS]:
        if not isinstance(item, dict):
            continue
        executor = item.get("executor") if isinstance(item.get("executor"), dict) else {}
        platforms = item.get("supported_platforms") or []
        if isinstance(platforms, str):
            platforms = [platforms]
        tests.append({
            "name": _text(item.get("name"), 300),
            "description_chars": len(_text(item.get("description"), 5000)),
            "platforms": [_text(p, 40) for p in platforms][:10],
            "executor": _text(executor.get("name"), 60),
            "has_command": bool(_text(executor.get("command"), 1)),
            "cleanup": bool(executor.get("cleanup_command")),
            "elevation_required": bool(item.get("elevation_required")),
        })
    if not technique and not tests:
        return {"ok": False, "error": "not an atomic test file"}
    return {"ok": True, "technique": technique, "display_name": name,
            "tests": len(tests), "items": tests}


def summary(tests: Any) -> Dict[str, Any]:
    """Platform/executor counts over atomic tests (offline)."""
    if not isinstance(tests, (list, tuple)):
        return {"ok": False, "error": "tests must be a list"}
    by_platform: Dict[str, int] = {}
    by_executor: Dict[str, int] = {}
    elevation = 0
    for test in tests:
        if not isinstance(test, dict):
            continue
        for platform in test.get("platforms") or []:
            by_platform[str(platform)] = by_platform.get(str(platform), 0) + 1
        executor = str(test.get("executor") or "(none)")
        by_executor[executor] = by_executor.get(executor, 0) + 1
        if test.get("elevation_required"):
            elevation += 1
    top = lambda mapping: [{"value": k, "count": v} for k, v in
                           sorted(mapping.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]
    return {"ok": True, "tests": len(tests), "elevation_required": elevation,
            "by_platform": top(by_platform), "by_executor": top(by_executor)}


def info() -> Dict[str, Any]:
    return {
        "number": 495,
        "name": "Atomic Red Team",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_atomic", "summary", "info"],
        "native_tools": ["art_parse", "art_summary", "art_info"],
        "limits": {"max_tests": MAX_TESTS},
        "note": "independent YAML-format parser; no test text copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_atomic(payload)


def tool_summary(tests: Any) -> Dict[str, Any]:
    return summary(tests)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_atomic", "summary", "info",
           "tool_parse", "tool_summary", "tool_info"]
