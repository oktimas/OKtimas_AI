"""Hassan's eleventh repo list (#1-#650, 2026-12-15) — agent platforms,
coding agents, RAG/memory, vector stores, evals/guardrails, local LLM serving,
UI kits, observability, dev infra, data/streaming, cloud, security, commerce,
education, media and IoT.

Exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_650v11.txt        num|owner/repo[|flag]

Two facts this module refuses to hide:

1. 634 of the 650 slugs the user pasted do not exist on GitHub as written —
   the list was generated with templated slugs (`<org>/lab-<thing>`,
   `vercel/lab-commerce`, `apache/lab-kafka`).  `scripts/verify_lesson_650v11_urls.py`
   asked GitHub directly: 16 exist as written, 634 are 404.
2. For the 404s, `scripts/resolve_lesson_650v11_aliases.py` proves a real repo
   behind the row in two evidence-only passes: deterministic stems
   (`owner/lab-x` -> `owner/x`) and GitHub search with a name match + star
   floor.  Anything unproven is `none` and reported, never invented.

So every row has exactly one of three outcomes:

    direct   — the slug as written exists (canonical name may differ)
    alias    — the slug as written is 404, the real repo is verified
    none     — no upstream GitHub repo could be verified (reported, not invented)

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    resolution(num) / domain_for(num) / status() / missing()
    tool_user_batch_650v11()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650v11.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_aliases.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650v11"

# Domain per numbered section of the list.  Every domain named here already
# exists in the merged `brain.empire_repos.DOMAIN_OPS` vocabulary of earlier
# batches; this batch adds no new op vocabulary (reuse before adding).
SECTION_RANGES = (
    (1, 26, "agent-architecture"),
    (27, 50, "code-intel"),
    (51, 53, "docs-tooling"),
    (54, 62, "code-intel"),
    (63, 79, "rag-graph"),
    (80, 85, "memory"),
    (86, 88, "graph-database"),
    (89, 100, "vector-search"),
    (101, 111, "rag-graph"),
    (112, 120, "benchmark"),
    (121, 127, "security-ops"),
    (128, 130, "prompt-optimization"),
    (131, 138, "inference-serving"),
    (139, 141, "ai-gateway"),
    (142, 153, "inference-serving"),
    (154, 168, "observability"),
    (169, 189, "ui-components"),
    (190, 193, "browser-automation"),
    (194, 197, "benchmark"),
    (198, 205, "test-automation"),
    (206, 217, "rtc-media"),
    (218, 243, "asr-speech"),
    (244, 266, "learning-science"),
    (267, 300, "learning-science"),
    (301, 340, "web-framework"),
    (341, 357, "web-framework"),
    (358, 372, "database"),
    (373, 392, "data-platform"),
    (393, 406, "bi-analytics"),
    (407, 427, "kubernetes"),
    (428, 435, "iac-terraform"),
    (436, 443, "identity-access"),
    (444, 458, "security-ops"),
    (459, 470, "payments-ledger"),
    (471, 477, "e-commerce"),
    (478, 481, "crm-helpdesk"),
    (482, 486, "scheduling"),
    (487, 491, "analytics"),
    (492, 497, "clinical-informatics"),
    (498, 514, "lms-platform"),
    (515, 519, "image"),
    (520, 530, "video"),
    (531, 534, "iot-home"),
    (535, 537, "rtc-media"),
    (538, 548, "photo-management"),
    (549, 557, "vpn-tunnel"),
    (558, 571, "workflow-orchestration"),
    (572, 579, "test-automation"),
    (580, 592, "baas-cms"),
    (593, 604, "vpn-tunnel"),
    (605, 625, "iot-home"),
    (626, 634, "self-hosting"),
    (635, 646, "observability"),
    (647, 650, "e-commerce"),
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE = {
    36: "prompt-optimization",        # BMAD-METHOD (spec-driven dev prompts)
    86: "graph-database", 87: "graph-database", 88: "graph-database",
    103: "rag-graph", 104: "benchmark", 105: "vector-search",
    106: "rag-graph", 107: "vector-search",
    142: "inference-serving", 143: "inference-serving",
    151: "prompt-optimization", 152: "prompt-optimization", 153: "prompt-optimization",
    188: "mcp-server", 189: "mcp-server",
    193: "terminal-shell",             # open-interpreter terminal UI
    244: "mobile-framework",           # freeCodeCamp mobile app
    331: "css-framework", 332: "ui-components", 333: "ui-components",
    334: "ui-components", 335: "ui-components", 336: "ui-components",
    337: "ui-components", 338: "ui-components",
    339: "icon-library", 340: "icon-library",
    341: "web-framework-go", 342: "web-framework-go", 343: "web-framework-go",
    344: "web-framework-go", 345: "web-framework-go",
    346: "web-framework-rust", 347: "web-framework-rust", 348: "web-framework-rust",
    349: "web-framework-jvm", 350: "web-framework-jvm",
    351: "web-framework-misc", 352: "web-framework-misc",
    353: "mobile-framework", 354: "mobile-framework", 355: "mobile-framework",
    356: "desktop-app", 357: "desktop-app",
    360: "baas-cms",                   # supabase auth
    364: "messaging", 365: "messaging", 366: "messaging", 367: "messaging",
    368: "search-engine", 369: "search-engine",
    370: "vector-search", 371: "vector-search", 372: "vector-search",
    378: "time-series", 379: "time-series", 380: "time-series",
    386: "cloud-storage", 387: "cloud-storage",
    398: "bi-analytics", 399: "bi-analytics", 400: "bi-analytics",
    401: "bi-analytics", 402: "bi-analytics", 403: "bi-analytics",
    404: "bi-analytics", 405: "bi-analytics", 406: "bi-analytics",
    418: "security-ops", 419: "security-ops",
    449: "dfir-forensics", 450: "dfir-forensics", 451: "dfir-forensics",
    452: "dfir-forensics", 453: "dfir-forensics", 454: "dfir-forensics",
    455: "dfir-forensics", 456: "dfir-forensics", 457: "dfir-forensics",
    458: "dfir-forensics",
    465: "accounting", 466: "accounting", 467: "accounting",
    498: "lms-platform", 499: "lms-platform", 500: "lms-platform",
    501: "lms-platform", 502: "lms-platform",
    503: "notebook", 504: "learning-science", 505: "learning-science",
    506: "legaltech", 507: "osint", 508: "civic-tech", 509: "civic-tech",
    510: "civic-tech", 511: "civic-tech", 512: "clinical-informatics",
    513: "workflow-orchestration", 514: "precision-ag",
    521: "video-editing", 522: "video", 523: "web-3d", 524: "web-3d",
    525: "game-engine", 526: "game-engine", 527: "robotics-middleware",
    528: "robotics-middleware", 529: "rl-environment", 530: "rl-environment",
    542: "game-library", 543: "game-library", 544: "game-library",
    545: "media-libs", 546: "media-libs", 547: "media-libs", 548: "media-libs",
    549: "network-privacy",
    580: "baas-cms", 581: "baas-cms", 582: "baas-cms", 583: "baas-cms",
    584: "database", 585: "database", 586: "database", 587: "database",
    588: "database", 589: "database", 590: "serverless", 591: "cloud-storage",
    592: "serverless",
    605: "3d-cad", 606: "3d-cad", 607: "game-engine", 608: "game-engine",
    609: "rl-environment", 610: "game-engine", 611: "web-3d", 612: "web-3d",
    613: "web-3d", 614: "web-3d", 615: "web-3d", 616: "home-automation",
    617: "iot-home", 618: "iot-home", 619: "iot-home", 620: "embedded-firmware",
    621: "embedded-firmware", 622: "embedded-firmware",
    623: "embedded-firmware", 624: "embedded-firmware",
    625: "self-hosting",
    626: "self-hosting", 627: "self-hosting", 628: "self-hosting",
    629: "self-hosting", 630: "self-hosting", 631: "self-hosting",
    632: "self-hosting", 633: "monitoring", 634: "observability",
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
        _ALIASES = _load_json(ALIAS_FILE, "rows")
    return _ALIASES


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk["full_name"],
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "stars": chk.get("stars", 0),
                "archived": chk.get("archived", False),
                "language": chk.get("language", ""),
                "default_branch": chk.get("default_branch", "main"),
                "evidence": "github-api:%s" % chk["full_name"]}
    alias = _aliases().get(str(num)) or {}
    if alias.get("status") == "alias" and alias.get("full_name"):
        return {"num": num, "how": "alias", "slug": alias["full_name"],
                "license": alias.get("license", "NOASSERTION"),
                "size_kb": alias.get("size_kb", 0),
                "stars": alias.get("stars", 0),
                "archived": alias.get("archived", False),
                "language": alias.get("language", ""),
                "default_branch": "main",
                "listed_as": alias.get("slug", ""),
                "method": alias.get("method", ""),
                "evidence": "github-%s:%s" % (alias.get("method", ""),
                                              alias.get("full_name"))}
    return {"num": num, "how": "none", "slug": "",
            "reason": "404 on GitHub and no verified repo behind the row"}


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
            "stars": res.get("stars", 0),
            "archived": res.get("archived", False),
            "evidence": res.get("evidence", ""),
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


def tool_user_batch_650v11(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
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
           "domain_for", "sections", "status", "missing", "tool_user_batch_650v11"]
