"""Hassan's eighth repo list (#1-#650, 2026-12-10) — AI serving / RAG / MCP /
automation stack.  Exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_650c.txt        num|owner/repo[|flag]

Two facts this module refuses to hide:

1. 526 of the 650 rows were written by hand with a guessed slug (the user asked
   "check karo" on each).  `scripts/verify_lesson_650c_urls.py` asked GitHub
   directly: 89 slugs exist as written, 561 do not.
2. For the ones that do not, `scripts/resolve_lesson_650c_aliases.py` resolves
   the repo the row LABEL names (e.g. row 510 is labelled "OmniParser Demo" and
   resolves to `microsoft/OmniParser`) and verifies it against the API.  An
   unverified guess is dropped, never integrated.

So every row has exactly one of three outcomes:

    direct   — the slug as written exists
    alias    — the slug as written is 404, the label's real repo is verified
    none     — no upstream GitHub repo could be verified (reported, not invented)

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    resolution(num) / domain_for(num) / status() / missing()
    tool_user_batch_650c()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650c.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650c_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650c_aliases.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650c"

# Domain per numbered section.  Every domain named here already exists in
# `brain.empire_repos.DOMAIN_OPS` unless it is one of the eight this batch adds
# (ai-gateway, spreadsheet, erp-suite, email-marketing, feature-flags,
# desktop-automation, notification, game-library) — reuse before adding.
SECTION_RANGES = (
    (1, 12, "inference-serving"),
    (13, 26, "ai-gateway"),
    (27, 40, "agent-sdk"),
    (41, 60, "training-systems"),
    (61, 80, "benchmark"),
    (81, 104, "rag-graph"),
    (105, 119, "vector-search"),
    (120, 131, "document-ai"),
    (132, 146, "memory"),
    (147, 150, "benchmark"),
    (151, 200, "mcp-server"),
    (201, 226, "workflow-orchestration"),
    (227, 245, "data-platform"),
    (246, 266, "bi-analytics"),
    (267, 276, "baas-cms"),
    (277, 292, "docs-tooling"),
    (293, 300, "spreadsheet"),
    (301, 320, "erp-suite"),
    (321, 341, "e-commerce"),
    (342, 351, "crm-helpdesk"),
    (352, 360, "scheduling"),
    (361, 367, "email-marketing"),
    (368, 380, "messaging"),
    (381, 384, "analytics"),
    (385, 390, "feature-flags"),
    (391, 400, "observability"),
    (401, 413, "clinical-informatics"),
    (414, 426, "learning-science"),
    (427, 440, "civic-tech"),
    (441, 450, "image"),
    (451, 475, "voice-stack"),
    (476, 500, "asr-speech"),
    (501, 517, "browser-automation"),
    (518, 534, "desktop-automation"),
    (535, 544, "test-automation"),
    (545, 552, "notification"),
    (553, 555, "email-server"),
    (556, 566, "game-engine"),
    (567, 576, "robotics-middleware"),
    (577, 583, "iot-home"),
    (584, 587, "rtc-media"),
    (588, 594, "video-editing"),
    (595, 597, "photo-management"),
    (598, 603, "game-library"),
    (604, 614, "mobile-framework"),
    (615, 636, "network-privacy"),
    (637, 650, "workflow-orchestration"),
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE = {
    9: "inference-serving",       # mosec — serving, not gateway
    12: "ai-gateway",             # litellm
    26: "ai-gateway",             # workers-ai provider
    64: "benchmark",              # catwalk — eval harness
    67: "benchmark",              # promptbench
    68: "benchmark",              # unitxt
    105: "rag-graph",             # FalkorDB GraphRAG
    106: "rag-graph",             # neo4j-genai
    116: "vector-search",         # opensearch neural search
    144: "rag-graph", 145: "rag-graph", 146: "rag-graph",
    201: "workflow-orchestration", 202: "workflow-orchestration",
    203: "workflow-orchestration", 207: "workflow-orchestration",
    214: "workflow-orchestration", 223: "workflow-orchestration",
    231: "data-platform",         # minio mc
    261: "ui-framework",          # flet gallery
    278: "baas-cms",              # ghost
    303: "crm-helpdesk",          # frappe crm
    304: "erp-suite",             # frappe hrms
    305: "e-commerce",            # frappe ecommerce_integrations
    319: "accounting",            # invoice ninja
    333: "e-commerce",            # shopware frontends
    355: "scheduling",            # pretix
    418: "learning-science",      # openedx
    527: "test-automation", 528: "test-automation", 529: "test-automation",
    530: "test-automation",
    542: "test-automation",
    557: "game-engine", 564: "game-engine", 565: "game-engine",
    566: "game-engine",
    588: "video-editing", 590: "video-editing", 592: "video-editing",
    593: "image", 594: "image",
    606: "task-queue",            # tasks/tasks
    619: "vpn-tunnel",            # wireguard
    636: "dns-proxy",             # AdGuard Home
}


def load_list(path: Path | None = None) -> List[Dict[str, Any]]:
    """Parse the list file into rows (num, slug, flag). Never renumbers."""
    target = path or LIST_FILE
    rows: List[Dict[str, Any]] = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            num = int(parts[0])
        except ValueError:
            continue
        rows.append({"num": num, "listed": parts[1], "flag": parts[2]})
    return rows


def _load_json(path: Path, key: str | None = None) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data.get(key, {}) if key else data


_CHECKS: dict | None = None
_ALIASES: dict | None = None


def _checks() -> dict:
    global _CHECKS
    if _CHECKS is None:
        _CHECKS = _load_json(CHECK_FILE, "rows")
    return _CHECKS


def _aliases() -> dict:
    global _ALIASES
    if _ALIASES is None:
        _ALIASES = _load_json(ALIAS_FILE, "aliases")
    return _ALIASES


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk["full_name"],
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "archived": chk.get("archived", False),
                "default_branch": chk.get("default_branch", "main")}
    alias = _aliases().get(str(num)) or {}
    if alias.get("slug"):
        return {"num": num, "how": "alias", "slug": alias["slug"],
                "license": alias.get("license", "NOASSERTION"),
                "size_kb": alias.get("size_kb", 0),
                "archived": alias.get("archived", False),
                "default_branch": alias.get("default_branch", "main"),
                "listed_as": alias.get("listed_as", "")}
    return {"num": num, "how": "none", "slug": "",
            "reason": "404 on GitHub and no verified repo behind the label"}


def rows() -> List[Dict[str, Any]]:
    """Every row, with its resolution attached (literal slug kept in `listed`)."""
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
            merged["reason"] = res["reason"]
        out.append(merged)
    return out


def repo_rows() -> List[Dict[str, Any]]:
    """Rows with a verified upstream repo (direct or alias)."""
    return [r for r in rows() if r["how"] in ("direct", "alias")]


def unresolved() -> List[Dict[str, Any]]:
    """Rows with no verifiable upstream repo — reported, never invented."""
    return [r for r in rows() if r["how"] == "none"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in repo_rows():
        out.setdefault(r["slug"].lower(), r)
    return out


def domain_for(num: int) -> str:
    """Registered domain for one row number (override first, then section)."""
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
    """Honest counts against the manifest on disk."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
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
    """Unique resolved rows whose repo is not in the manifest yet."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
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


def tool_user_batch_650c(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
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
           "domain_for", "sections", "status", "missing", "tool_user_batch_650c"]
