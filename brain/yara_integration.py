"""YARA — rule language parser (600-list #485).

Upstream: https://github.com/VirusTotal/yara
License: **BSD-3-Clause** (verified via GitHub API 2026-12-10). yara-python has no
Python 3.15 wheel and its C build fails here (`install_blocked`), so this module
is an **independent parser** for YARA rule text — no YARA code is copied.

Ops (offline, deterministic)
    parse_rules(text)     YARA source -> rules with meta/strings/condition
    summarize(rules)      counts of rules/strings/conditions
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/VirusTotal/yara"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-10); independent parser"
MAX_TEXT = 2_000_000
MAX_RULES = 500

RULE_RE = re.compile(r"(?is)\brule\s+([A-Za-z_][\w]*)\s*(?::\s*([A-Za-z0-9_\s]+))?\{(.*?)\n\}")
META_RE = re.compile(r'(?is)\bmeta\s*:\s*(.*?)(?=\bstrings\s*:|\bcondition\s*:|\Z)')
STRINGS_RE = re.compile(r'(?is)\bstrings\s*:\s*(.*?)(?=\bcondition\s*:|\Z)')
COND_RE = re.compile(r"(?is)\bcondition\s*:\s*(.+)$")


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def _meta_block(block: str) -> Dict[str, Any]:
    meta: Dict[str, Any] = {}
    for line in block.split("\n"):
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().rstrip(":")
        if not key or not value:
            continue
        raw = value.strip()
        if raw.startswith('"') and raw.endswith('"'):
            meta[key] = raw[1:-1]
        elif raw.lower() in ("true", "false"):
            meta[key] = raw.lower() == "true"
        else:
            try:
                meta[key] = int(raw)
            except ValueError:
                meta[key] = raw
    return meta


def _string_defs(block: str) -> List[Dict[str, Any]]:
    defs: List[Dict[str, Any]] = []
    for line in block.split("\n"):
        line = line.strip()
        if not line or not line.startswith("$"):
            continue
        name, _, rest = line.partition("=")
        value = rest.strip()
        kind = "text"
        if value.startswith("{"):
            kind = "hex"
        elif value.startswith("/"):
            kind = "regex"
        defs.append({"id": _text(name, 60), "kind": kind,
                     "value": _text(value, 400)})
    return defs


def parse_rules(payload: str) -> Dict[str, Any]:
    """Parse YARA source into rule records (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    rules: List[Dict[str, Any]] = []
    for match in RULE_RE.finditer(payload):
        if len(rules) >= MAX_RULES:
            break
        name = _text(match.group(1), 120)
        tags = [_text(t, 60) for t in (match.group(2) or "").split() if t.strip()]
        body = match.group(3) or ""
        meta_match = META_RE.search(body)
        strings_match = STRINGS_RE.search(body)
        cond_match = COND_RE.search(body)
        rules.append({
            "name": name,
            "tags": tags[:20],
            "meta": _meta_block(meta_match.group(1)) if meta_match else {},
            "strings": _string_defs(strings_match.group(1)) if strings_match else [],
            "condition": _text(cond_match.group(1), 500) if cond_match else "",
        })
    if not rules:
        return {"ok": False, "error": "no rules found"}
    return {"ok": True, "count": len(rules), "rules": rules}


def summarize(rules: Any) -> Dict[str, Any]:
    """Summary over parsed rules (offline)."""
    if not isinstance(rules, (list, tuple)):
        return {"ok": False, "error": "rules must be a list"}
    strings_total = 0
    with_condition = 0
    by_tag: Dict[str, int] = {}
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        strings_total += len(rule.get("strings") or [])
        if rule.get("condition"):
            with_condition += 1
        for tag in rule.get("tags") or []:
            by_tag[str(tag)] = by_tag.get(str(tag), 0) + 1
    ordered = [{"tag": k, "count": v}
               for k, v in sorted(by_tag.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]
    return {"ok": True, "rules": len(rules), "strings": strings_total,
            "with_condition": with_condition, "tags": ordered}


def info() -> Dict[str, Any]:
    return {
        "number": 485,
        "name": "YARA (rule parser)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_rules", "summarize", "info"],
        "native_tools": ["yara_parse", "yara_summary", "yara_info"],
        "install_blocked": "yara-python: no cp315 wheel; C build failed 2026-12-10",
        "limits": {"max_rules": MAX_RULES},
        "note": "independent YARA-source parser; no YARA code copied",
    }


def tool_parse(payload: str) -> Dict[str, Any]:
    return parse_rules(payload)


def tool_summary(rules: Any) -> Dict[str, Any]:
    return summarize(rules)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_rules", "summarize", "info",
           "tool_parse", "tool_summary", "tool_info"]
