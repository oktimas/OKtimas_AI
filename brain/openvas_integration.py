"""OpenVAS / GVM — vulnerability report parser (600-list #477).

Upstream: https://github.com/greenbone/openvas-scanner
License: **GPL-2.0** (verified via GitHub API 2026-12-10). No scanner code is
copied; this module independently parses the public GVM **XML report** format
using the standard library.

Ops (offline, deterministic)
    parse_report(xml_text)     GVM XML -> findings + severity summary
    info()
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

REPO = "https://github.com/greenbone/openvas-scanner"
LICENSE = "GPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-2.0 (2026-12-10); independent parser"
MAX_TEXT = 20_000_000
MAX_FINDINGS = 5_000


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _float(value: Any) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


def _level(severity: float) -> str:
    if severity >= 9.0:
        return "critical"
    if severity >= 7.0:
        return "high"
    if severity >= 4.0:
        return "medium"
    if severity > 0.0:
        return "low"
    return "log"


def parse_report(payload: str) -> Dict[str, Any]:
    """Parse a GVM/OpenVAS XML report (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    text = payload.lstrip("\ufeff")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return {"ok": False, "error": f"invalid XML: {exc}"}
    findings: List[Dict[str, Any]] = []
    for result in root.iter("result"):
        if len(findings) >= MAX_FINDINGS:
            break
        name = _text(result.findtext("name"), 300)
        host = _text(result.findtext("host"), 200)
        port = _text(result.findtext("port"), 40)
        severity = _float(result.findtext("severity"))
        threat = _text(result.findtext("threat"), 40)
        nvt = result.find("nvt")
        oid = ""
        if nvt is not None:
            oid = _text(nvt.get("oid") or nvt.findtext("oid"), 80)
        cves: List[str] = []
        for ref in result.iter("ref"):
            if _text(ref.get("type"), 20).lower() in ("cve", "cves"):
                value = _text(ref.text, 40)
                if value:
                    cves.append(value)
        findings.append({"name": name, "host": host, "port": port,
                         "severity": round(severity, 2), "level": _level(severity),
                         "threat": threat, "oid": oid, "cves": cves[:10]})
    counts: Dict[str, int] = {}
    by_host: Dict[str, int] = {}
    for finding in findings:
        counts[finding["level"]] = counts.get(finding["level"], 0) + 1
        host = finding["host"] or "(unknown)"
        by_host[host] = by_host.get(host, 0) + 1
    top_hosts = [{"host": k, "findings": v}
                 for k, v in sorted(by_host.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]
    return {"ok": True, "findings": len(findings),
            "by_level": counts, "hosts": top_hosts,
            "results": findings[:200]}


def info() -> Dict[str, Any]:
    return {
        "number": 477,
        "name": "OpenVAS/GVM (report parser)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_report", "info"],
        "native_tools": ["openvas_report", "openvas_info"],
        "limits": {"max_findings": MAX_FINDINGS},
        "note": "independent XML report parser; no OpenVAS code copied",
    }


def tool_report(payload: str) -> Dict[str, Any]:
    return parse_report(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_report", "info", "tool_report", "tool_info"]
