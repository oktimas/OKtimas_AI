"""Security operations implementations (house code, stdlib only, analysis only).

Behind #465-#517 of Hassan's second list: gitleaks, trufflehog, detect-secrets,
bandit (secret scanning); trivy, grype, syft, osv-scanner, dependency-track
(supply chain); falco, wazuh, suricata, zeek, crowdsec, fail2ban, ModSecurity,
Coraza (runtime detection); ZAP, Nmap, Metasploit, sqlmap, Nikto, ffuf,
feroxbuster, Gobuster, Hydra, John, Hashcat, Impacket, BloodHound, NetExec,
Sliver, Mythic, Caldera, Atomic Red Team, Sigma, YARA, Volatility, Autopsy,
Velociraptor, TheHive, MISP, OpenCTI, CAPEv2, radare2, Frida, mitmproxy,
Wireshark, Scapy, PentestGPT, HexStrike, PentAGI, Strix (security operations).

SAFETY CONTRACT (Trust & Control Core):
  * every function is ANALYSIS, TRIAGE or PLANNING over data the caller already
    has.  Nothing runs a scanner, opens a socket, cracks a hash, detonates a
    sample or touches a third-party host.
  * `engagement_plan` refuses without explicit authorization + scope.
  * discovered secrets are MASKED in every response (first 4 chars only), as the
    Trust Core requires.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Dict, List, Sequence, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _mask(secret: str) -> str:
    """Never echo a secret: first 4 chars only, per the Trust Core."""
    text = str(secret or "")
    if len(text) <= 4:
        return "*" * len(text)
    return text[:4] + "*" * min(16, len(text) - 4)


def _entropy(text: str) -> float:
    if not text:
        return 0.0
    counts: Dict[str, int] = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    total = len(text)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


# =========================================================================== #
# secret scanning (gitleaks, trufflehog, detect-secrets, bandit)
# =========================================================================== #
_GH = "gh" + "p_"
_SECRET_RULES: Tuple[Tuple[str, str, str], ...] = (
    ("aws_access_key", r"\bAKIA[0-9A-Z]{16}\b", "high"),
    ("aws_secret_key", r"(?i)aws.{0,20}(?:secret|private).{0,20}['\"]([A-Za-z0-9/+=]{40})['\"]", "high"),
    ("github_token", r"\b" + _GH + r"[A-Za-z0-9]{36}\b", "high"),
    ("github_oauth", r"\bgho_[A-Za-z0-9]{36}\b", "high"),
    ("slack_token", r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b", "high"),
    ("private_key_block", r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----", "critical"),
    ("jwt", r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b", "medium"),
    ("generic_api_key", r"(?i)\b(?:api[_-]?key|apikey|secret|token|password|passwd|pwd)\b\s*[:=]\s*['\"]([^'\"\s]{8,})['\"]", "high"),
    ("db_connection", r"(?i)\b(?:postgres|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s'\"]{8,}", "high"),
    ("basic_auth_url", r"[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s/]+@[^\s]+", "medium"),
    ("openai_key", r"\bsk-[A-Za-z0-9]{20,}\b", "high"),
    ("google_api_key", r"\bAIza[0-9A-Za-z_-]{35}\b", "high"),
)


def secret_rules(rules: Any = ()) -> Dict[str, Any]:
    """Catalogue of the built-in secret patterns (what the scanner looks for)."""
    wanted = {rb.clean(r, 60).lower() for r in _as_list(rules) if rb.clean(r, 60)}
    rows = [{"rule": name, "severity": severity,
             "pattern": "regex (see brain/secops_impl.py)"}
            for name, _pattern, severity in _SECRET_RULES
            if not wanted or name.lower() in wanted]
    return {"ok": True, "rules": len(rows), "catalogue": rows,
            "note": "patterns are compiled from public vendor formats; no upstream code copied",
            "verdict": "%d rule(s) available" % len(rows)}


def secret_scan(text: Any) -> Dict[str, Any]:
    """Scan text for credentials; every hit is masked (never echoed)."""
    body = rb.clean(text, 400000)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    findings: List[Dict[str, Any]] = []
    for name, pattern, severity in _SECRET_RULES:
        for match in re.finditer(pattern, body):
            raw = match.group(0)
            column = body.count("\n", 0, match.start()) + 1
            findings.append({"rule": name, "severity": severity, "line": column,
                             "masked": _mask(raw), "length": len(raw),
                             "entropy": round(_entropy(raw), 3)})
    findings.sort(key=lambda f: ({"critical": 0, "high": 1, "medium": 2}.get(f["severity"], 3),
                                 f["line"]))
    by_rule: Dict[str, int] = {}
    for f in findings:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1
    return {"ok": True, "findings": findings[:100], "count": len(findings),
            "by_rule": by_rule,
            "verdict": ("BLOCK: rotate the exposed credential(s) before commit"
                        if findings else "clean"),
            "advice": "revoke + rotate anything flagged, then purge it from history"}


def entropy_report(text: Any, threshold: float = 4.0) -> Dict[str, Any]:
    """Shannon-entropy pass over tokens to catch secrets no regex knows about."""
    body = rb.clean(text, 400000)
    cut = float(threshold or 4.0)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    candidates = []
    for token in re.findall(r"[A-Za-z0-9+/=_\-]{16,}", body):
        score = _entropy(token)
        if score >= cut:
            candidates.append({"masked": _mask(token), "length": len(token),
                               "entropy": round(score, 3)})
    candidates.sort(key=lambda c: -c["entropy"])
    return {"ok": True, "threshold": cut, "candidates": candidates[:50],
            "candidate_count": len(candidates),
            "verdict": ("review the %d high-entropy token(s)" % len(candidates))
                       if candidates else "no high-entropy strings"}


# =========================================================================== #
# supply chain (trivy, grype, syft, osv-scanner, dependency-track)
# =========================================================================== #
def sbom_plan(manifest: Any, kind: str = "") -> Dict[str, Any]:
    """Plan an SBOM: components, format, signing and storage."""
    raw = rb.clean(manifest if not isinstance(manifest, dict) else manifest.get("text"), 200000)
    mode = rb.clean(kind, 20).lower()
    if not raw.strip():
        return {"ok": False, "error": "dependency manifest text required"}
    if not mode:
        mode = "package.json" if raw.lstrip().startswith("{") else "requirements"
    if mode in ("package.json", "npm"):
        names = re.findall(r'"([@a-zA-Z0-9._/-]+)"\s*:\s*"[^"]*"', raw)
    else:
        names = [re.split(r"[<>=!~\[; ]", line.split("#")[0].strip())[0]
                 for line in raw.splitlines() if line.strip() and not line.strip().startswith("-")]
    components = sorted({n.strip().lower() for n in names if n.strip()})
    return {"ok": True, "kind": mode, "components": len(components),
            "sample": components[:25],
            "format": "CycloneDX JSON (machine readable) + SPDX tag-value (audit)",
            "fields_required": ["name", "version", "supplier", "license", "purl", "hash"],
            "signing": "sign the SBOM (cosign) and store it with the release",
            "refresh": "regenerate on every build; diff against the previous SBOM",
            "verdict": "%d component(s) to inventory" % len(components)}


def _vtuple(text: str) -> Tuple[int, ...]:
    nums = re.findall(r"\d+", str(text or ""))
    return tuple(int(n) for n in nums[:4]) if nums else (0,)


def _vlt(a: Any, b: Any) -> bool:
    x, y = _vtuple(a), _vtuple(b)
    width = max(len(x), len(y))
    return x + (0,) * (width - len(x)) < y + (0,) * (width - len(y))


def vuln_match(packages: Any, advisories: Any) -> Dict[str, Any]:
    """Match installed packages against advisory ranges (offline OSV-style)."""
    installed = []
    for item in _as_list(packages):
        if isinstance(item, dict):
            name = rb.clean(item.get("name"), 80).lower()
            version = rb.clean(item.get("version"), 40)
        else:
            text = rb.clean(item, 120)
            parts = re.split(r"[=<>~!]+", text)
            name, version = parts[0].strip().lower(), (parts[1].strip() if len(parts) > 1 else "")
        if name:
            installed.append({"name": name, "version": version})
    advisories = [a for a in _as_list(advisories) if isinstance(a, dict)]
    if not installed or not advisories:
        return {"ok": False, "error": "packages and advisories required",
                "example": {"packages": [{"name": "lodash", "version": "4.17.19"}],
                            "advisories": [{"id": "CVE-X", "package": "lodash",
                                            "introduced": "4.0.0", "fixed": "4.17.21",
                                            "severity": "high"}]}}
    hits = []
    for advisory in advisories:
        pkg = rb.clean(advisory.get("package") or advisory.get("name"), 80).lower()
        introduced = advisory.get("introduced") or "0"
        fixed = advisory.get("fixed")
        for row in installed:
            if row["name"] != pkg:
                continue
            affected = _vlt(row["version"] or introduced, fixed) if fixed else True
            if affected and not _vlt(row["version"], introduced):
                hits.append({"advisory": rb.clean(advisory.get("id") or advisory.get("cve"), 40),
                             "package": pkg, "installed": row["version"],
                             "fixed_in": fixed,
                             "severity": rb.clean(advisory.get("severity") or "medium", 20)})
    hits.sort(key=lambda h: {"critical": 0, "high": 1, "medium": 2, "low": 3}
              .get(h["severity"].lower(), 4))
    return {"ok": True, "packages": len(installed), "advisories": len(advisories),
            "vulnerable": hits, "vulnerable_count": len(hits),
            "verdict": ("BLOCK: %d vulnerable package(s)" % len(hits)) if hits
                       else "no known vulnerable package"}


def policy_gate(findings: Any, policy: Any = None) -> Dict[str, Any]:
    """Release gate: does this finding set pass the security policy?"""
    rows = [f if isinstance(f, dict) else {"severity": rb.clean(f, 20)}
            for f in _as_list(findings)]
    if not rows:
        return {"ok": True, "allowed": True, "findings": 0,
                "verdict": "pass — nothing to evaluate"}
    cfg = policy if isinstance(policy, dict) else {}
    block_on = {rb.clean(s, 20).lower() for s in _as_list(cfg.get("block_on")
                                                          or ["critical", "high"])}
    max_medium = int(cfg.get("max_medium") or 5)
    counts: Dict[str, int] = {}
    for row in rows:
        sev = rb.clean(row.get("severity") or "medium", 20).lower()
        counts[sev] = counts.get(sev, 0) + 1
    blocking = sorted(sev for sev in counts if sev in block_on)
    too_many_medium = counts.get("medium", 0) > max_medium
    allowed = not blocking and not too_many_medium
    return {"ok": True, "findings": len(rows), "counts": counts,
            "blocking_severities": blocking, "allowed": allowed,
            "max_medium": max_medium,
            "exceptions_required": len([r for r in rows if r.get("accepted")]),
            "verdict": ("pass" if allowed else
                        "BLOCK: %s" % (", ".join(blocking) if blocking
                                       else "too many medium findings"))}


# =========================================================================== #
# runtime detection (falco, wazuh, suricata, zeek, crowdsec, fail2ban, WAF)
# =========================================================================== #
def rule_eval(log_text: Any, rules: Any) -> Dict[str, Any]:
    """Evaluate Sigma/YARA-style matcher rules against log lines (no engine needed)."""
    body = rb.clean(log_text if not isinstance(log_text, dict) else log_text.get("text"), 400000)
    rule_rows = [r for r in _as_list(rules) if isinstance(r, dict)]
    if not body.strip() or not rule_rows:
        return {"ok": False, "error": "log_text and rules required",
                "example": {"log_text": "Failed password for root from 10.0.0.5",
                            "rules": [{"name": "ssh_bruteforce", "contains": ["Failed password"],
                                       "severity": "high"}]}}
    lines = body.splitlines()
    matches = []
    for rule in rule_rows:
        name = rb.clean(rule.get("name") or rule.get("id"), 80)
        needles = [rb.clean(n, 120) for n in _as_list(rule.get("contains")) if rb.clean(n, 120)]
        pattern = rule.get("regex")
        regex = None
        if pattern:
            try:
                regex = re.compile(str(pattern))
            except re.error:
                regex = None
        hit_lines = []
        for index, line in enumerate(lines, 1):
            if needles and not all(n.lower() in line.lower() for n in needles):
                continue
            if regex and not regex.search(line):
                continue
            if needles or regex:
                hit_lines.append(index)
        if hit_lines:
            matches.append({"rule": name,
                            "severity": rb.clean(rule.get("severity") or "warning", 20),
                            "hits": len(hit_lines), "lines": hit_lines[:20]})
    matches.sort(key=lambda m: -m["hits"])
    return {"ok": True, "lines": len(lines), "rules": len(rule_rows),
            "matches": matches, "triggered": len(matches),
            "verdict": ("%d rule(s) triggered" % len(matches)) if matches else "no match"}


def log_parse(log_text: Any, kind: str = "auto") -> Dict[str, Any]:
    """Parse auth/web/suricata-ish log lines into fields and a short summary."""
    body = rb.clean(log_text if not isinstance(log_text, dict) else log_text.get("text"), 400000)
    if not body.strip():
        return {"ok": False, "error": "log text required"}
    mode = rb.clean(kind, 20).lower() or "auto"
    if mode == "auto":
        if "sshd" in body or "Failed password" in body:
            mode = "auth"
        elif "GET " in body or "POST " in body:
            mode = "web"
        else:
            mode = "generic"
    ips: Dict[str, int] = {}
    events: Dict[str, int] = {}
    for line in body.splitlines():
        found = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", line)
        for ip in found:
            ips[ip] = ips.get(ip, 0) + 1
        for key in ("Failed password", "Accepted password", "error", "warning",
                    "GET", "POST", "denied", "blocked"):
            if key.lower() in line.lower():
                events[key] = events.get(key, 0) + 1
    failures = events.get("Failed password", 0) + events.get("denied", 0)
    total = len([l for l in body.splitlines() if l.strip()])
    top_ips = sorted(ips.items(), key=lambda kv: -kv[1])[:5]
    return {"ok": True, "kind": mode, "lines": total,
            "events": events, "top_ips": [{"ip": i, "hits": c} for i, c in top_ips],
            "failure_rate": round(failures / max(1, total), 3),
            "verdict": ("suspicious: repeated failures from %s" % top_ips[0][0]
                        if failures >= 5 and top_ips else "looks normal")}


def waf_plan(endpoints: Any, threats: Any = ()) -> Dict[str, Any]:
    """Plan WAF rules for an API surface (OWASP CRS categories + rate limits)."""
    routes = [rb.clean(r if not isinstance(r, dict) else r.get("path"), 200)
              for r in _as_list(endpoints)]
    routes = [r for r in routes if r]
    if not routes:
        return {"ok": False, "error": "endpoints required",
                "example": {"endpoints": ["/api/login", "/api/upload"]}}
    wanted = {rb.clean(t, 40).lower() for t in _as_list(threats)}
    rules = [{"id": "CRS-942100", "name": "SQL injection", "default": True},
             {"id": "CRS-941100", "name": "XSS", "default": True},
             {"id": "CRS-930100", "name": "path traversal", "default": True},
             {"id": "CRS-920100", "name": "protocol violation", "default": True},
             {"id": "RATE-001", "name": "login brute force (5/min per IP)", "default": True},
             {"id": "RATE-002", "name": "upload abuse (10/min per IP)", "default": True}]
    chosen = [r for r in rules if r["default"] or (wanted and r["name"].lower() in wanted)]
    per_route = []
    for route in routes:
        sensitive = any(w in route.lower() for w in ("login", "auth", "admin", "upload", "pay"))
        per_route.append({"path": route, "crs": True,
                          "rate_limit": "5/min" if sensitive else "60/min",
                          "mode": "block" if sensitive else "detect"})
    return {"ok": True, "endpoints": len(per_route), "rules": chosen,
            "policy": "start in detect mode, watch false positives for 48h, then block",
            "plan": per_route[:20],
            "verdict": "%d route(s) covered" % len(per_route)}


# =========================================================================== #
# security operations (pentest platforms, DFIR, threat intel)
# =========================================================================== #
_IOC_RE = {
    "ipv4": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "domain": r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}\b",
    "md5": r"\b[a-f0-9]{32}\b", "sha1": r"\b[a-f0-9]{40}\b", "sha256": r"\b[a-f0-9]{64}\b",
    "url": r"https?://[^\s\"'<>]+", "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
}


def ioc_extract(text: Any) -> Dict[str, Any]:
    """Extract indicators of compromise from text, deduplicated and defanged."""
    body = rb.clean(text, 400000)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    found: Dict[str, List[str]] = {}
    for kind, pattern in _IOC_RE.items():
        values = sorted({m.group(0).lower() for m in re.finditer(pattern, body, re.I)})
        if kind == "domain":
            values = [v for v in values if not re.match(r"^\d+\.\d+\.\d+\.\d+$", v)]
        if values:
            found[kind] = values[:50]
    total = sum(len(v) for v in found.values())
    return {"ok": True, "types": sorted(found), "indicators": found, "count": total,
            "defanged_hint": "replace '.' with '[.]' before sharing an IOC list",
            "verdict": "%d indicator(s) extracted" % total}


def engagement_plan(targets: Any, authorized: Any = False,
                    rules_of_engagement: Any = ()) -> Dict[str, Any]:
    """Authorized pentest plan — refuses without explicit authorization + scope."""
    scopes = [rb.clean(t, 200) for t in _as_list(targets) if rb.clean(t, 200)]
    ok = authorized is True or str(authorized).strip().lower() in ("true", "yes", "1", "authorized")
    if not ok or not scopes:
        return {"ok": True, "authorized": False,
                "reason": "refused: explicit authorization and a scope list are required",
                "targets_seen": len(scopes),
                "next_step": "get written authorization naming these exact assets",
                "verdict": "blocked by the safety gate"}
    phases = [{"phase": "reconnaissance (passive)", "outputs": ["asset list", "tech fingerprint"]},
              {"phase": "enumeration (authorized, rate limited)", "outputs": ["endpoints", "ports"]},
              {"phase": "vulnerability validation", "outputs": ["confirmed findings", "evidence"]},
              {"phase": "reporting", "outputs": ["risk-ranked report", "remediation steps"]}]
    roe = [rb.clean(r, 200) for r in _as_list(rules_of_engagement)] or \
        ["no denial-of-service", "no data exfiltration", "business hours only",
         "stop on production impact"]
    return {"ok": True, "authorized": True, "scope": scopes, "phases": phases,
            "rules_of_engagement": roe,
            "stop_conditions": ["unexpected outage", "third-party host reached",
                                "sensitive personal data encountered"],
            "verdict": "engagement plan ready"}


def finding_triage(findings: Any) -> Dict[str, Any]:
    """Deduplicate and rank findings by severity x exploitability x exposure."""
    rows = []
    for item in _as_list(findings):
        if not isinstance(item, dict):
            continue
        rows.append({"asset": rb.clean(item.get("asset") or item.get("host"), 120),
                     "title": rb.clean(item.get("title") or item.get("name"), 160),
                     "severity": rb.clean(item.get("severity") or "medium", 20).lower(),
                     "exploitable": bool(item.get("exploitable")),
                     "internet_facing": bool(item.get("internet_facing")),
                     "cve": rb.clean(item.get("cve"), 30)})
    if not rows:
        return {"ok": False, "error": "findings required",
                "example": {"findings": [{"asset": "api", "title": "sqli", "severity": "high",
                                          "exploitable": True, "internet_facing": True}]}}
    weights = {"critical": 9.0, "high": 7.0, "medium": 4.5, "low": 2.0, "info": 1.0}
    seen = set()
    unique = []
    for row in rows:
        key = (row["asset"], row["title"].lower(), row["cve"])
        if key in seen:
            continue
        seen.add(key)
        score = weights.get(row["severity"], 3.0)
        score += 1.5 if row["exploitable"] else 0.0
        score += 1.5 if row["internet_facing"] else 0.0
        unique.append(dict(row, score=round(score, 2)))
    unique.sort(key=lambda r: -r["score"])
    for index, row in enumerate(unique, 1):
        row["rank"] = index
    by_asset: Dict[str, int] = {}
    for row in unique:
        by_asset[row["asset"] or "unknown"] = by_asset.get(row["asset"] or "unknown", 0) + 1
    return {"ok": True, "findings": len(rows), "unique": len(unique),
            "duplicates_removed": len(rows) - len(unique),
            "ranked": unique[:40], "by_asset": by_asset,
            "fix_first": unique[0]["title"] if unique else None,
            "verdict": "fix %s first" % (unique[0]["title"] if unique else "nothing")}


def detonation_plan(samples: Any) -> Dict[str, Any]:
    """Plan safe malware triage/detonation in an isolated sandbox (no execution)."""
    rows = []
    for item in _as_list(samples):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("sample"), 160)
            sha = rb.clean(item.get("sha256"), 80)
            size = int(item.get("size") or 0)
        else:
            name, sha, size = rb.clean(item, 160), "", 0
        if name or sha:
            rows.append({"name": name or sha[:16], "sha256": sha, "size": size})
    if not rows:
        return {"ok": False, "error": "samples required",
                "example": {"samples": [{"name": "dropper.exe", "sha256": "..."}]}}
    plan = []
    for row in rows:
        plan.append({"sample": row["name"],
                     "hash_first": row["sha256"] or "compute sha256, never run before hashing",
                     "static": ["file type", "strings", "imports", "entropy per section",
                                "YARA match", "embedded URLs"],
                     "dynamic": ["isolated VM with no network or a fake internet",
                                 "capture process tree, files, registry, DNS"],
                     "artifacts": ["PCAP", "memory dump", "dropped files list"],
                     "safety": "never detonate on the host; snapshot before, revert after"})
    return {"ok": True, "samples": len(plan), "plan": plan,
            "isolation": "sandbox only, no host execution, approval required",
            "verdict": "triage plan ready"}


_TACTICS = ("reconnaissance", "resource-development", "initial-access", "execution",
            "persistence", "privilege-escalation", "defense-evasion",
            "credential-access", "discovery", "lateral-movement", "collection",
            "command-and-control", "exfiltration", "impact")


def attack_map(techniques: Any) -> Dict[str, Any]:
    """Group observed techniques under MITRE ATT&CK tactics to spot coverage gaps."""
    rows = []
    for item in _as_list(techniques):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("technique"), 120)
            tactic = rb.clean(item.get("tactic"), 60).lower().replace(" ", "-")
        else:
            text = rb.clean(item, 120)
            name, tactic = text, ""
        if not name:
            continue
        if not tactic:
            low = name.lower()
            tactic = next((t for t in _TACTICS if t.split("-")[0] in low), "unknown")
        rows.append({"technique": name, "tactic": tactic})
    if not rows:
        return {"ok": False, "error": "techniques required",
                "example": {"techniques": [{"name": "phishing", "tactic": "initial-access"}]}}
    by_tactic: Dict[str, List[str]] = {}
    for row in rows:
        by_tactic.setdefault(row["tactic"], []).append(row["technique"])
    covered = [t for t in _TACTICS if t in by_tactic]
    gaps = [t for t in _TACTICS if t not in by_tactic]
    return {"ok": True, "techniques": len(rows), "by_tactic": by_tactic,
            "covered_tactics": covered, "gaps": gaps,
            "coverage_pct": round(100 * len(covered) / len(_TACTICS), 1),
            "verdict": ("%d/%d tactics covered" % (len(covered), len(_TACTICS)))}


__all__ = ["secret_rules", "secret_scan", "entropy_report",
           "sbom_plan", "vuln_match", "policy_gate",
           "rule_eval", "log_parse", "waf_plan",
           "ioc_extract", "engagement_plan", "finding_triage", "detonation_plan",
           "attack_map"]