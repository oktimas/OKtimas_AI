"""Hassan's ninth repo list (#1-#650, 2026-12-15) — learning / cloud / stack corpus.
Exact order, never renumbered.

Source of truth:

    brain/data/empire_user_list_650gk.txt        num|owner/repo[|flag]
    brain/data/empire_batch_650gk_url_check.json api.github.com answer per row
    brain/data/empire_batch_650gk_aliases.json  404 rows -> the repo the label names

479 of the 650 rows carry the user's own "check karo" flag: the slug was a guess
(`docker/compose-hub`, `kubernetes/ingress-hub`, …).  Three honest outcomes:

    direct   — the slug as written exists
    alias    — slug 404, the label's real repo resolved AND api-verified
    none     — no upstream GitHub repo verified (reported, never invented)

Batch id is `650gk`, not `650g`/`650h`: two other sessions were writing those
files concurrently and repeatedly replaced them.

Public API mirrors `brain.user_batch_650c`:
    rows() / repo_rows() / unresolved() / by_num() / by_slug()
    resolution(num) / domain_for(num) / sections() / status() / missing()
    tool_user_batch_650gk()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650gk.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650gk_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650gk_aliases.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650gk"

# Domain per numbered section.  Only `learning-corpus` and `cloud-sdk` are new
# vocabulary (declared in `brain/empire_domains_lesson_650gk.py`); every other
# domain already exists in `brain.empire_repos.DOMAIN_OPS` and is reused.
SECTION_RANGES = (
    (1, 70, "learning-corpus"),
    (71, 140, "cloud-sdk"),
    (141, 170, "web-framework"),
    (171, 173, "desktop-app"),
    (174, 195, "baas-cms"),
    (196, 210, "ui-components"),
    (211, 220, "prompt-optimization"),
    (221, 236, "mlops-platform"),
    (237, 280, "agent-sdk"),
    (281, 300, "ml-framework"),
    (301, 306, "time-series"),
    (307, 312, "statistics"),
    (313, 322, "datasets"),
    (323, 340, "mlops-platform"),
    (341, 355, "database"),
    (356, 365, "task-queue"),
    (366, 379, "search-engine"),
    (380, 387, "graph-database"),
    (388, 400, "data-platform"),
    (401, 405, "container-build"),
    (406, 412, "kubernetes"),
    (413, 418, "iac-terraform"),
    (419, 422, "security-ops"),
    (423, 432, "observability"),
    (433, 434, "scaffolding"),
    (435, 444, "iac-terraform"),
    (445, 450, "security-ops"),
    (451, 460, "dfir-forensics"),
    (461, 470, "secrets-crypto"),
    (471, 483, "secrets-scan"),
    (484, 487, "security-ops"),
    (488, 500, "fintech"),
    (501, 520, "erp-suite"),
    (521, 530, "crm-helpdesk"),
    (531, 550, "messaging"),
    (551, 560, "voice-stack"),
    (561, 570, "messaging"),
    (571, 576, "workflow-orchestration"),
    (577, 580, "test-automation"),
    (581, 600, "mobile-framework"),
    (601, 610, "embedded-firmware"),
    (611, 624, "robotics-middleware"),
    (625, 635, "self-hosting"),
    (636, 650, "observability"),
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE = {
    22: "vcs-release",          # github/gitignore
    40: "security-wordlists",   # SecLists
    44: "learning-corpus",      # Web-Dev-For-Beginners
    46: "web-framework",        # WebFundamentals
    47: "web-animation",        # lottie-web
    57: "learning-corpus",      # nodeschool discussions
    63: "learning-corpus",      # cs50/python
    91: "test-automation",      # playwright
    92: "terminal-shell",       # terminal
    93: "desktop-app",          # PowerToys
    94: "learning-corpus",      # TypeScript-Handbook
    146: "database",            # supabase/supabase
    157: "serverless",          # cloudflare/workers-sdk
    171: "desktop-app",         # awesome-tauri
    172: "desktop-app",         # electron/fiddle
    220: "game-engine",         # Hunyuan GameCraft
    229: "datasets",            # Orca AgentInstruct
    590: "mobile-framework",
    605: "home-automation",     # Frigate
    606: "embedded-firmware",   # arduino
    607: "embedded-firmware",   # FastLED
    608: "embedded-firmware",   # WLED
    610: "embedded-firmware",   # pico
    625: "game-engine",         # Godot shaders
    626: "game-engine",         # bevy website
    627: "web-3d",              # three.js journey
    628: "web-3d",              # babylon materials
    629: "web-3d",              # OpenXR loader
    630: "home-automation",     # HACS
    631: "self-hosting",        # CasaOS
    632: "self-hosting",        # umbrel
    633: "self-hosting",        # yunohost
    634: "self-hosting",        # caprover
    635: "self-hosting",        # portainer
    636: "self-hosting",        # homarr
    637: "monitoring",          # uptime kuma
    638: "monitoring",          # netdata
    647: "e-commerce",          # medusa plugins
    648: "e-commerce",          # saleor apps
    649: "e-commerce",          # vendure plugin
    650: "e-commerce",          # magento pwa
}


def _load(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_list() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    if not LIST_FILE.exists():
        return rows
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            rows.append({"num": int(parts[0]), "listed": parts[1], "flag": parts[2]})
        except ValueError:
            continue
    return rows


def _check() -> Dict[str, Dict[str, Any]]:
    return _load(CHECK_FILE, {}).get("rows", {})


def _aliases() -> Dict[str, Dict[str, Any]]:
    return _load(ALIAS_FILE, {}).get("rows", {})


def resolution(num: int) -> Dict[str, Any]:
    """One row's verified outcome: direct | alias | none, plus the evidence."""
    key = str(num)
    check = _check().get(key) or {}
    alias = _aliases().get(key) or {}
    if alias.get("slug") and alias.get("how") != "none":
        how = "direct" if alias.get("how") == "direct" else "alias"
        return {"how": how, "slug": alias["slug"], "evidence": alias.get("evidence", ""),
                "license": "", "size_kb": 0, "archived": False}
    if check.get("status") == "ok":
        full = check.get("full_name") or check.get("slug", "")
        how = "direct" if full.lower() == str(check.get("slug", "")).lower() else "alias"
        return {"how": how, "slug": full, "evidence": "url_check",
                "license": check.get("license", ""), "size_kb": check.get("size_kb", 0),
                "archived": check.get("archived", False)}
    return {"how": "none", "slug": "", "evidence": (check.get("status") or "unverified")
            if check else "not checked", "reason": "no upstream GitHub repo verified",
            "license": "", "size_kb": 0, "archived": False}


def rows() -> List[Dict[str, Any]]:
    """Every row with its resolution attached (literal slug kept in `listed`)."""
    out = []
    for row in load_list():
        res = resolution(row["num"])
        merged = dict(row)
        merged.update({
            "how": res["how"],
            "slug": res["slug"],
            "license": res.get("license", ""),
            "size_kb": res.get("size_kb", 0),
            "archived": res.get("archived", False),
        })
        if res["how"] == "none":
            merged["reason"] = res.get("reason", "")
        out.append(merged)
    return out


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo (direct or alias)."""
    return [r for r in rows() if r["how"] in ("direct", "alias")]


def unresolved() -> List[Dict[str, Any]]:
    return [r for r in rows() if r["how"] == "none"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug"].lower(), r)
    return out


def domain_for(num: int) -> str:
    if num in DOMAIN_OVERRIDE:
        return DOMAIN_OVERRIDE[num]
    for lo, hi, domain in SECTION_RANGES:
        if lo <= num <= hi:
            return domain
    return "general"


def sections() -> List[Dict[str, Any]]:
    out = []
    for lo, hi, domain in SECTION_RANGES:
        names = [r["slug"] for r in repo_rows() if lo <= r["num"] <= hi]
        out.append({"from": lo, "to": hi, "domain": domain, "repos": len(names)})
    return out


def status() -> Dict[str, Any]:
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    rr = repo_rows()
    unique = {r["slug"].lower() for r in rr}
    return {
        "list": LIST_ID,
        "rows": len(rows()),
        "resolved_direct": sum(1 for r in rows() if r["how"] == "direct"),
        "resolved_alias": sum(1 for r in rows() if r["how"] == "alias"),
        "no_upstream": len(unresolved()),
        "repo_rows": len(rr),
        "unique_slugs": len(unique),
        "in_manifest": len([u for u in unique if u in known]),
        "missing_from_manifest": len([u for u in unique if u not in known]),
    }


def missing() -> List[Dict[str, Any]]:
    manifest = _load(SPECS_FILE, [])
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    seen: set[str] = set()
    out = []
    for r in repo_rows():
        key = r["slug"].lower()
        if key in known or key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def tool_user_batch_650gk(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | missing | unresolved | resolve."""
    act = str(action or "status").strip().lower()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "unresolved":
        rows_ = unresolved()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "resolve":
        return {"ok": True, **resolution(int(kwargs.get("num") or 0))}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "DOMAIN_OVERRIDE",
           "rows", "repo_rows", "unresolved", "by_num", "by_slug", "resolution",
           "domain_for", "sections", "status", "missing", "tool_user_batch_650gk"]
