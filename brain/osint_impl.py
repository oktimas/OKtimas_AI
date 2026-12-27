"""OSINT / social capture / HTTP / attack-surface implementations (house code).

Behind #421-#464 of Hassan's second list: yt-dlp, gallery-dl, youtube-transcript-api,
instaloader, snscrape, PRAW, Tweepy, Mastodon.py, atproto (social capture);
theHarvester, SpiderFoot, Sherlock, Maigret, Holehe, recon-ng, Photon,
EyeWitness, Shodan, Censys, GHunt, PhoneInfoga, social-analyzer, OSINT-Framework,
awesome-osint (OSINT); exiftool, warcio, pywb, ReplayWeb.page, Browsertrix,
Heritrix, HTTrack (archiving); curl, HTTPie, xh (HTTP clients); Amass, Subfinder,
httpx, Nuclei, Katana, Naabu, dnsx, assetfinder, waybackurls, gau (attack surface).

SAFETY CONTRACT (from the Trust & Control Core — not negotiable):
  * every op here is a PLAN, an ANALYSIS or TRIAGE.  Nothing executes a scan,
    a request, a login or a download against a third party.
  * the ops that describe reconnaissance (`asset_enum_plan`, `dns_plan`,
    `scan_scope_check`) refuse to answer until the caller passes
    `authorized=True` together with an explicit `scope`.  There is no override
    switch and no default-true.
  * passive only: no brute force, no credential attacks, no exploit execution.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Dict, List, Sequence, Tuple
from urllib.parse import urlparse

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _authorized(flag: Any, scope: Any) -> Tuple[bool, str]:
    """The gate: explicit authorization AND a non-empty scope, or nothing happens."""
    ok = flag is True or str(flag).strip().lower() in ("true", "yes", "1", "authorized")
    scopes = [rb.clean(s, 200) for s in _as_list(scope) if rb.clean(s, 200)]
    if not ok:
        return False, "refused: this op needs explicit authorization (authorized=True)"
    if not scopes:
        return False, "refused: an explicit scope list is required (domains/IPs/accounts you own)"
    return True, ""


# =========================================================================== #
# social capture (yt-dlp, gallery-dl, youtube-transcript-api, instaloader, …)
# =========================================================================== #
def media_plan(url: str, want: Any = ()) -> Dict[str, Any]:
    """Plan a media download: format ladder, subtitles, filenames (no download)."""
    target = rb.clean(url, 500)
    if not target:
        return {"ok": False, "error": "url required"}
    host = urlparse(target).netloc.lower()
    kind = ("video" if any(h in host for h in ("youtube", "youtu.be", "vimeo", "twitch"))
            else "image-gallery" if any(h in host for h in ("instagram", "flickr", "pixiv"))
            else "unknown")
    wants = [rb.clean(w, 40).lower() for w in _as_list(want)] or ["best"]
    ladder = {
        "video": ["1080p mp4 (h264)", "720p mp4 (fallback)", "audio-only m4a"],
        "image-gallery": ["original resolution", "web-sized jpg", "metadata sidecar"],
        "unknown": ["probe first (list formats), then pick"],
    }[kind]
    return {"ok": True, "url": target, "kind": kind, "wanted": wants,
            "format_ladder": ladder,
            "subtitles": "download auto-subs + keep the .vtt alongside the media",
            "filename": "%(uploader)s/%(upload_date)s - %(title).80s [%(id)s].%(ext)s",
            "sidecar": "save the metadata JSON next to every file (reproducible)",
            "rate_limit": "one request every 2s, stop on HTTP 429",
            "note": "plan only — the download itself needs the user's approval",
            "verdict": "plan ready"}


def transcript_plan(video_url: str, languages: Any = ()) -> Dict[str, Any]:
    """Plan a transcript fetch: language preference order and cleaning steps."""
    url = rb.clean(video_url, 500)
    if not url:
        return {"ok": False, "error": "video url required"}
    langs = [rb.clean(l, 12) for l in _as_list(languages)] or ["en"]
    return {"ok": True, "url": url, "language_order": langs,
            "fallbacks": ["auto-generated in the requested language",
                          "auto-translate from the original language",
                          "manual captions if published"],
            "cleaning": ["drop [Music]/[Applause] markers",
                         "merge rolling auto-caption duplicates",
                         "fix sentence punctuation per segment"],
            "output": {"segments": "start, end, text", "plain": "joined text",
                       "chars_per_minute_estimate": 900},
            "verdict": "plan ready"}


def profile_export_plan(accounts: Any) -> Dict[str, Any]:
    """Plan a lawful profile export (your own accounts / public metadata only)."""
    rows = [rb.clean(a if not isinstance(a, dict) else a.get("account"), 120) for a in _as_list(accounts)]
    rows = [r for r in rows if r]
    if not rows:
        return {"ok": False, "error": "accounts required",
                "example": {"accounts": [{"account": "my_handle", "platform": "mastodon"}]}}
    plan = [{"account": a, "fields": ["profile", "own posts", "media metadata"],
             "rate": "respect the platform limit: 1 request / 2s, honour Retry-After",
             "store": "brain/data/<platform>_export.json"} for a in rows]
    return {"ok": True, "accounts": len(plan), "plan": plan,
            "policy": "own accounts and public metadata only; no scraping of private data",
            "verdict": "plan ready"}


def social_search_plan(query: str, platforms: Any = ()) -> Dict[str, Any]:
    """Plan a cross-platform public search (terms + filters + rate limits)."""
    text = rb.clean(query, 300)
    if not text:
        return {"ok": False, "error": "query required"}
    plats = [rb.clean(p, 40).lower() for p in _as_list(platforms)] or \
            ["reddit", "mastodon", "bluesky", "youtube"]
    per = {"reddit": "search endpoint with sort=new, page 100",
           "mastodon": "public timeline search (instance-specific)",
           "bluesky": "app.bsky.feed.searchPosts",
           "youtube": "search.list with publishedAfter filter",
           "twitter": "official API tier only"}
    return {"ok": True, "query": text, "platforms": plats,
            "per_platform": {p: per.get(p, "official API only") for p in plats},
            "filters": {"language": "auto-detect", "date_window_days": 30},
            "rate": "one platform at a time, exponential backoff on 429",
            "verdict": "plan ready"}


# =========================================================================== #
# OSINT (theHarvester, SpiderFoot, Sherlock, Maigret, Holehe, Shodan, …)
# =========================================================================== #
def footprint_plan(domain: str, depth: str = "passive") -> Dict[str, Any]:
    """Passive OSINT plan for a domain you control (sources + expected artefacts)."""
    target = rb.clean(domain, 200).lower()
    if not target:
        return {"ok": False, "error": "domain required (the one you own or are authorized for)"}
    level = rb.clean(depth, 20).lower() or "passive"
    sources = [{"source": "certificate transparency logs", "gives": "subdomains"},
               {"source": "public DNS (A/MX/TXT/NS)", "gives": "infrastructure"},
               {"source": "search engines / cached pages", "gives": "documents, emails"},
               {"source": "public code hosting search", "gives": "leaked references"}]
    if level != "passive":
        sources.append({"source": "active DNS zone walk", "gives": "extra hostnames",
                        "requires": "authorized=True"})
    return {"ok": True, "domain": target, "depth": level, "sources": sources,
            "expected_artefacts": ["subdomains", "mail servers", "hosting providers",
                                   "public emails", "exposed documents"],
            "guardrail": "passive by default; active steps stay gated behind authorization",
            "verdict": "plan ready"}


def username_check(usernames: Any, platforms: Any = ()) -> Dict[str, Any]:
    """Checklist for a username footprint across public platforms (no requests)."""
    names = [rb.clean(u, 80) for u in _as_list(usernames) if rb.clean(u, 80)]
    if not names:
        return {"ok": False, "error": "usernames required",
                "example": {"usernames": ["hassan"], "platforms": ["github", "reddit"]}}
    plats = [rb.clean(p, 60).lower() for p in _as_list(platforms)] or \
            ["github", "reddit", "gitlab", "mastodon", "hackernews", "youtube"]
    matrix = []
    for name in names:
        for plat in plats:
            matrix.append({"username": name, "platform": plat,
                           "url": "https://%s/%s" % (plat, name),
                           "check": "HTTP 200 with the profile title, else absent"})
    return {"ok": True, "usernames": len(names), "platforms": len(plats),
            "checks": matrix[:100], "checks_total": len(matrix),
            "rate": "1 request / 3s per platform; stop after 3 consecutive 429",
            "verdict": "%d public check(s) planned" % len(matrix)}


def metadata_extract(payload: Any) -> Dict[str, Any]:
    """Extract document metadata from raw text/JSON-ish dumps (exiftool style)."""
    text = rb.clean(payload if not isinstance(payload, dict) else payload.get("text"), 200000)
    data = payload if isinstance(payload, dict) else {}
    findings: Dict[str, Any] = {}

    def _grab(pattern: str) -> List[str]:
        return sorted({m.group(0) for m in re.finditer(pattern, text)})[:20]

    findings["emails"] = _grab(r"[\w.+-]+@[\w-]+\.[\w.]+")
    findings["urls"] = _grab(r"https?://[^\s\"'<>]+")
    findings["ips"] = _grab(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
    findings["hashes"] = _grab(r"\b[a-f0-9]{32,64}\b")
    for key in ("author", "creator", "producer", "title", "created", "modified",
                "gps", "make", "model", "software"):
        if data.get(key):
            findings[key] = data[key]
    identifiable = bool(findings["emails"] or findings["ips"] or data.get("gps"))
    return {"ok": True, "bytes_scanned": len(text),
            "fields": {k: v for k, v in findings.items() if v},
            "personal_data_present": identifiable,
            "advice": ("redact emails/IPs/GPS before sharing this document"
                       if identifiable else "no obvious personal identifiers"),
            "verdict": "metadata found" if any(findings.values()) else "no metadata"}


def exposure_score(findings: Any) -> Dict[str, Any]:
    """Score how exposed an asset is, from the findings an OSINT run produced."""
    items = [f if isinstance(f, dict) else {"type": rb.clean(f, 60)} for f in _as_list(findings)]
    if not items:
        return {"ok": False, "error": "findings required",
                "example": {"findings": [{"type": "leaked_api_key", "severity": "high"}]}}
    weights = {"leaked_api_key": 40, "password": 40, "private_key": 45,
               "open_admin_panel": 30, "internal_ip": 10, "email": 8,
               "subdomain": 5, "public_document": 12, "exposed_bucket": 35}
    severity = {"critical": 1.5, "high": 1.3, "medium": 1.1, "low": 1.0}
    score = 0.0
    for item in items:
        base = weights.get(str(item.get("type", "")).lower(), 10)
        score += base * severity.get(str(item.get("severity", "medium")).lower(), 1.0)
    normalized = min(100.0, round(score, 1))
    return {"ok": True, "findings": len(items), "score": normalized,
            "band": ("critical" if normalized >= 70 else "high" if normalized >= 45
                     else "medium" if normalized >= 20 else "low"),
            "top_actions": ["rotate any leaked credential immediately",
                            "close the public admin surface",
                            "remove personal data from public documents"],
            "verdict": "exposure %s" % ("must fix now" if normalized >= 45 else "monitor")}


# =========================================================================== #
# web archiving (warcio, pywb, ReplayWeb.page, Browsertrix, Heritrix, HTTrack)
# =========================================================================== #
def warc_plan(urls: Any, scopes: Any = ()) -> Dict[str, Any]:
    """Plan a WARC capture: scope rules, dedupe, size estimate."""
    targets = [rb.clean(u, 500) for u in _as_list(urls) if rb.clean(u, 500)]
    if not targets:
        return {"ok": False, "error": "urls required"}
    scope_rules = [rb.clean(s, 200) for s in _as_list(scopes)] or \
        [urlparse(t).netloc for t in targets]
    hosts = sorted({h for h in scope_rules if h})
    est = len(targets) * 1.6      # MB per page including assets (conservative)
    return {"ok": True, "seeds": len(targets), "scope_hosts": hosts,
            "includes": ["HTML", "images", "CSS/JS", "fonts (optional)"],
            "excludes": ["analytics beacons", "ads", "video unless explicitly in scope"],
            "dedupe": "WARC digest dedupe (identical payload stored once)",
            "estimated_mb": round(est, 1),
            "robots": "respect robots.txt unless the target is your own domain",
            "verdict": "capture plan ready"}


def replay_plan(warc_meta: Any) -> Dict[str, Any]:
    """Plan a replay/serving setup for captured WARC data (pywb style)."""
    meta = warc_meta if isinstance(warc_meta, dict) else {}
    pages = int(meta.get("pages") or 0)
    size_mb = float(meta.get("size_mb") or 0.0)
    if not pages and not size_mb:
        return {"ok": False, "error": "warc metadata required",
                "example": {"pages": 1200, "size_mb": 1800}}
    return {"ok": True, "pages": pages, "size_mb": size_mb,
            "index": "CDXJ index over the WARC (pywb) or a single-file bundle",
            "routes": ["/replay/<timestamp>/<url>", "/collection search"],
            "requirements": ["static file server", "range requests enabled"],
            "checks": ["a captured page replays with assets",
                       "timestamp routing resolves the closest capture"],
            "verdict": "replay plan ready"}


# =========================================================================== #
# HTTP clients (curl, HTTPie, xh)
# =========================================================================== #
def request_plan(url: str, method: str = "GET", headers: Any = None,
                 payload: Any = None) -> Dict[str, Any]:
    """Build a safe request plan: method, headers, body, timeout, retries."""
    target = rb.clean(url, 1000)
    if not target:
        return {"ok": False, "error": "url required"}
    verb = (rb.clean(method, 10) or "GET").upper()
    hdrs = {rb.clean(k, 60): rb.clean(v, 300) for k, v in (headers or {}).items()} \
        if isinstance(headers, dict) else {}
    safe = {"User-Agent": "oktimas-agent/1.0", "Accept": "application/json"}
    safe.update({k: v for k, v in hdrs.items() if k.lower() != "authorization"})
    body = payload if payload is not None else None
    risks = []
    if verb not in ("GET", "HEAD", "OPTIONS"):
        risks.append("state-changing method — needs user approval")
    if "authorization" in {k.lower() for k in hdrs}:
        risks.append("credential header present — keep it out of logs")
    if target.startswith("http://"):
        risks.append("plain HTTP — use https when the host supports it")
    return {"ok": True, "method": verb, "url": target,
            "headers": safe, "body_keys": sorted(body)[:20] if isinstance(body, dict) else None,
            "timeout_s": 20, "retries": {"attempts": 3, "backoff": "0.5s, 1s, 2s",
                                          "retry_on": [429, 500, 502, 503, 504]},
            "risks": risks,
            "verdict": "read-only request" if not risks else "review the risks first"}


def curl_build(url: str, method: str = "GET", headers: Any = None,
               data: str = "") -> Dict[str, Any]:
    """Produce an equivalent curl command (quoted, copy-paste safe)."""
    plan = request_plan(url, method, headers, None)
    if not plan.get("ok"):
        return plan
    parts = ["curl", "-sS", "-X", plan["method"]]
    for key, value in plan["headers"].items():
        parts.extend(["-H", "'%s: %s'" % (key, value.replace("'", ""))])
    if data:
        parts.extend(["--data-raw", "'%s'" % rb.clean(data, 2000).replace("'", "")])
    parts.append("'%s'" % plan["url"])
    command = " ".join(parts)
    return {"ok": True, "command": command, "method": plan["method"],
            "url": plan["url"], "length": len(command),
            "verdict": "curl command ready"}


def response_audit(status: Any, headers: Any = None, body: str = "") -> Dict[str, Any]:
    """Audit an HTTP response: status class, caching, security headers, size."""
    try:
        code = int(status)
    except Exception:
        return {"ok": False, "error": "numeric status required"}
    hdrs = {rb.clean(k, 60).lower(): rb.clean(v, 300)
            for k, v in (headers or {}).items()} if isinstance(headers, dict) else {}
    expected = ["content-type", "cache-control", "strict-transport-security",
                "content-security-policy", "x-content-type-options"]
    missing = [h for h in expected if h not in hdrs]
    issues = []
    if code >= 500:
        issues.append("server error — retry with backoff, then alert")
    if code == 429:
        issues.append("rate limited — honour Retry-After (%s)" % hdrs.get("retry-after", "unset"))
    if code >= 200 and code < 300 and "content-type" not in hdrs:
        issues.append("no content-type — sniffing risk")
    return {"ok": True, "status": code, "class": "%dxx" % (code // 100),
            "content_type": hdrs.get("content-type", ""),
            "cached": "cache-control" in hdrs,
            "missing_security_headers": missing,
            "body_chars": len(body or ""),
            "issues": issues,
            "verdict": "healthy" if not issues else "review the issues"}


# =========================================================================== #
# attack surface (Amass, Subfinder, httpx, Nuclei, Katana, Naabu, dnsx, …)
# =========================================================================== #
def scan_scope_check(scope: Any, authorized: Any = False) -> Dict[str, Any]:
    """The gate in front of every active step: is this scope authorized?"""
    ok, why = _authorized(authorized, scope)
    entries = [rb.clean(s, 200) for s in _as_list(scope) if rb.clean(s, 200)]
    wildcards = [e for e in entries if e.startswith("*.")]
    out_of_scope_risk = [e for e in entries if e in ("*", "0.0.0.0/0", "::/0")]
    if not ok:
        return {"ok": True, "authorized": False, "reason": why,
                "scope_entries": len(entries),
                "next_step": "ask Hassan for written authorization naming these assets",
                "verdict": "blocked by the safety gate"}
    return {"ok": True, "authorized": True, "scope_entries": len(entries),
            "wildcards": wildcards, "dangerous_scope": out_of_scope_risk,
            "allowed_actions": ["passive enumeration", "documented rate-limited checks"],
            "forbidden": ["exploitation", "credential attacks", "denial of service",
                          "any host outside the scope list"],
            "verdict": "scope accepted" if not out_of_scope_risk else
                       "remove the wildcard scope before scanning"}


def asset_enum_plan(domain: str, authorized: Any = False, depth: str = "passive") -> Dict[str, Any]:
    """Plan subdomain/asset enumeration — refuses without authorization."""
    gate = scan_scope_check([domain] if domain else [], authorized)
    if not gate.get("authorized"):
        return {"ok": True, "authorized": False, "reason": gate["reason"],
                "domain": rb.clean(domain, 200), "verdict": "blocked by the safety gate"}
    target = rb.clean(domain, 200).lower()
    steps = [{"step": 1, "tool": "subfinder/assetfinder", "gives": "passive subdomains"},
             {"step": 2, "tool": "dnsx", "gives": "resolve + filter live hosts"},
             {"step": 3, "tool": "httpx", "gives": "status, title, tech fingerprint"},
             {"step": 4, "tool": "katana", "gives": "crawl in-scope URLs"}]
    if rb.clean(depth, 20).lower() == "active":
        steps.append({"step": 5, "tool": "naabu", "gives": "port map (rate limited)",
                      "requires": "authorized=True + documented rate"})
    return {"ok": True, "authorized": True, "domain": target, "depth": rb.clean(depth, 20),
            "steps": steps, "rate": "10 requests/s max, 1 worker per host",
            "stop_rules": ["429 or 403 repeated 3x", "any host outside scope"],
            "verdict": "enumeration plan ready"}


def dns_plan(domains: Any, authorized: Any = False) -> Dict[str, Any]:
    """Plan DNS enumeration: record types, resolvers, wildcard detection."""
    scopes = [rb.clean(d, 200) for d in _as_list(domains) if rb.clean(d, 200)]
    gate = scan_scope_check(scopes, authorized)
    if not gate.get("authorized"):
        return {"ok": True, "authorized": False, "reason": gate["reason"],
                "verdict": "blocked by the safety gate"}
    return {"ok": True, "authorized": True, "domains": len(scopes),
            "record_types": ["A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "CAA"],
            "wildcard_check": "query a random subdomain first; if it resolves, mark the zone wildcard",
            "resolvers": "two public resolvers, sequential queries",
            "output": "one JSON row per (domain, type, value, ttl)",
            "verdict": "DNS plan ready"}


__all__ = ["media_plan", "transcript_plan", "profile_export_plan", "social_search_plan",
           "footprint_plan", "username_check", "metadata_extract", "exposure_score",
           "warc_plan", "replay_plan",
           "request_plan", "curl_build", "response_audit",
           "scan_scope_check", "asset_enum_plan", "dns_plan"]