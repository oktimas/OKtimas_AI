#!/usr/bin/env python
"""Mission #47 — Static security scan (read-only, redacted output).

Finds likely secrets and risky code patterns. It never prints a full secret:
matches are truncated to the first 4 chars plus [REDACTED]. Findings are
signals for human review, not proof of compromise.

Usage:
    python -B -m reliability.security_scan --root . --report path.json
"""
from __future__ import annotations

import argparse
import dataclasses
import fnmatch
import json
import os
import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple

DEFAULT_EXCLUDES = {
    ".git", "__pycache__", ".oktimas-snapshots", "node_modules", ".venv",
    "venv", "screenshots", "browser_profile", "repos", "skills",
    "runs", "snapshots", ".pytest_cache",
}

Rule = Tuple[str, str, Any, str]


def _rule(name: str, severity: str, pattern: str) -> Rule:
    return name, severity, re.compile(pattern), severity


RULES: List[Rule] = [
    _rule("aws_access_key", "high", r"AKIA[0-9A-Z]{16}"),
    _rule("openai_style_key", "high", r"sk-[A-Za-z0-9]{20,}"),
    _rule("github_token", "high", r"gh[pousr]_[A-Za-z0-9]{20,}"),
    _rule("private_key_block", "high",
          r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    _rule("dangerous_eval", "medium", r"\beval\s*\("),
    _rule("dangerous_exec", "medium", r"\bexec\s*\("),
    _rule("shell_true", "medium",
          r"subprocess\.(?:run|call|Popen)\([^\n]*shell\s*=\s*True"),
    _rule("hardcoded_secret", "medium",
          r"(?i)(password|passwd|secret)\s*[:=]\s*['\"][^'\"]{6,}['\"]"),
]


@dataclass
class Finding:
    rule: str
    severity: str
    file: str
    line: int
    match_redacted: str


def _redact(text: str) -> str:
    clean = str(text or "")
    if len(clean) <= 4:
        return "****"
    return clean[:4] + "...[REDACTED]"


def scan_path(root: str,
              rules: Optional[List[Rule]] = None,
              exclude_dirs: Optional[Iterable[str]] = None,
              allow_paths: Optional[Iterable[str]] = None,
              max_findings: int = 500) -> Dict[str, Any]:
    root_abs = os.path.abspath(root)
    excludes = set(exclude_dirs) if exclude_dirs is not None \
        else set(DEFAULT_EXCLUDES)
    allowed = {str(p).replace("\\", "/").lstrip("./")
               for p in (allow_paths or [])}
    active = list(rules) if rules is not None else RULES
    findings: List[Finding] = []
    scanned = 0
    truncated = False

    for dirpath, dirnames, filenames in os.walk(root_abs, topdown=True):
        dirnames[:] = sorted(d for d in dirnames if d not in excludes)
        for filename in sorted(filenames):
            full = os.path.join(dirpath, filename)
            rel = os.path.relpath(full, root_abs).replace("\\", "/")
            if rel in allowed or any(fnmatch.fnmatch(rel, pat)
                                     for pat in allowed):
                continue
            if os.path.getsize(full) > 2_000_000:
                continue
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    for line_no, line in enumerate(fh, 1):
                        for name, severity, pattern, _ in active:
                            for match in pattern.finditer(line):
                                findings.append(Finding(
                                    name, severity, rel, line_no,
                                    _redact(match.group(0))))
                                if len(findings) >= max_findings:
                                    truncated = True
                                    break
                            if truncated:
                                break
                        if truncated:
                            break
                    scanned += 1
            except OSError:
                continue
            if truncated:
                break
        if truncated:
            break

    by_severity: Dict[str, int] = {}
    for finding in findings:
        by_severity[finding.severity] = by_severity.get(
            finding.severity, 0) + 1
    return {
        "root": root_abs,
        "scanned_files": scanned,
        "finding_count": len(findings),
        "by_severity": dict(sorted(by_severity.items())),
        "findings": [dataclasses.asdict(f) for f in findings],
        "truncated": truncated,
        "note": "redacted signals for human review; not a compromise verdict",
    }


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="security-scan")
    ap.add_argument("--root", default=".")
    ap.add_argument("--report", default="")
    ap.add_argument("--max-findings", type=int, default=500)
    args = ap.parse_args(argv)
    report = scan_path(args.root, max_findings=args.max_findings)
    print(json.dumps({
        "root": report["root"],
        "scanned_files": report["scanned_files"],
        "finding_count": report["finding_count"],
        "by_severity": report["by_severity"],
        "truncated": report["truncated"],
    }, ensure_ascii=False, indent=2))
    if args.report:
        print("REPORT:", write_report(report, args.report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
