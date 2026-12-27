"""Hassan's ninth repo list (#1-#650, 2026-12-10) — dev tooling / editors /
mobile / game/3D / homelab / IaC / observability / security / docs / commerce.
Exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_650d.txt        num|owner/repo[|flag]

Two facts this module refuses to hide:

1. 200 of the 650 rows were written by hand with a guessed slug (203 rows carry
   the user's own "check karo" flag).  `scripts/verify_lesson_650d_urls.py`
   asked GitHub directly: 450 slugs exist as written, 200 do not.
2. For the ones that do not, `scripts/resolve_lesson_650d_aliases.py` collects
   verified candidates and `scripts/apply_lesson_650d_aliases.py` records only
   the links a human/Brain-verified pass accepted.  An unverified guess is
   dropped, never integrated.

So every row has exactly one of three outcomes:

    direct   — the slug as written exists
    alias    — the slug as written is 404, the real repo is verified
    none     — no upstream GitHub repo could be verified (reported, not invented)

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    resolution(num) / domain_for(num) / status() / missing()
    tool_user_batch_650d()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650d.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650d_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650d_aliases.json"
MANUAL_FILE = ROOT / "brain" / "data" / "empire_batch_650d_manual.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650d"

# Domain per numbered section.  Every domain named here already exists in
# `brain.empire_repos.DOMAIN_OPS` unless it is one of the two this batch adds
# (iac-terraform, embedded-firmware) — reuse before adding.
SECTION_RANGES = (
    (1, 50, "cicd-pipeline"),
    (51, 100, "editor-ide"),
    (101, 150, "editor-ide"),
    (151, 200, "mobile-framework"),
    (201, 250, "mobile-framework"),
    (251, 300, "desktop-app"),
    (301, 350, "game-engine"),
    (351, 375, "3d-cad"),
    (376, 400, "game-engine"),
    (401, 420, "iot-home"),
    (421, 450, "self-hosting"),
    (451, 466, "iac-terraform"),
    (467, 500, "kubernetes"),
    (501, 550, "observability"),
    (551, 600, "security-ops"),
    (601, 650, "docs-tooling"),
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE = {
    259: "notes", 260: "notes", 261: "notes", 262: "notes", 263: "notes",
    264: "notes", 265: "notes", 266: "notes", 267: "notes", 268: "notes",
    269: "diagramming", 270: "diagramming", 271: "diagramming", 272: "diagramming",
    275: "image", 276: "image", 277: "image", 278: "image",
    279: "daw-audio", 280: "music-library", 281: "daw-audio", 282: "daw-audio",
    283: "daw-audio", 284: "daw-audio", 285: "music-programming",
    286: "music-programming", 287: "daw-audio", 288: "daw-audio", 289: "daw-audio",
    290: "daw-audio", 291: "live-coding", 292: "live-coding", 293: "live-coding",
    294: "live-coding", 295: "live-coding", 296: "web-animation",
    297: "media-libs", 298: "media-libs", 299: "media-libs", 300: "media-libs",
    373: "game-engine", 374: "game-engine", 375: "game-engine", 376: "game-engine",
    377: "game-engine", 378: "game-engine",
    388: "web-3d", 389: "web-3d", 390: "web-3d", 391: "web-3d", 392: "web-3d",
    393: "web-3d", 394: "web-3d", 395: "web-3d",
    396: "simulation", 397: "simulation", 398: "simulation", 399: "simulation",
    400: "simulation",
    401: "iot-home", 402: "iot-home", 403: "iot-home",
    404: "iot-home", 405: "iot-home", 406: "iot-home",
    407: "home-automation", 408: "home-automation", 409: "home-automation",
    410: "home-automation", 411: "home-automation", 412: "home-automation",
    413: "home-automation", 414: "home-automation", 415: "home-automation",
    416: "home-automation",
    417: "embedded-firmware", 418: "embedded-firmware", 419: "embedded-firmware",
    420: "embedded-firmware", 421: "embedded-firmware", 422: "embedded-firmware",
    423: "embedded-firmware", 424: "embedded-firmware", 425: "embedded-firmware",
    426: "embedded-firmware", 427: "embedded-firmware", 428: "embedded-firmware",
    429: "embedded-firmware", 430: "embedded-firmware", 431: "embedded-firmware",
    432: "embedded-firmware", 433: "embedded-firmware", 434: "embedded-firmware",
    448: "dashboard-app", 449: "dashboard-app", 450: "dashboard-app",
    493: "supply-chain", 494: "supply-chain", 495: "supply-chain",
    496: "supply-chain", 497: "supply-chain", 498: "supply-chain",
    499: "supply-chain", 500: "supply-chain",
    516: "kubernetes", 517: "kubernetes", 518: "kubernetes", 519: "kubernetes",
    520: "kubernetes", 521: "kubernetes", 522: "kubernetes", 523: "kubernetes",
    524: "kubernetes", 525: "kubernetes", 526: "observability",
    572: "security-ops", 573: "security-ops", 574: "security-ops",
    575: "dfir-forensics", 576: "dfir-forensics", 577: "dfir-forensics",
    578: "dfir-forensics", 579: "dfir-forensics", 580: "dfir-forensics",
    581: "dfir-forensics", 582: "dfir-forensics", 583: "dfir-forensics",
    584: "malware-analysis", 585: "malware-analysis", 586: "malware-analysis",
    587: "malware-analysis", 588: "dfir-forensics", 589: "dfir-forensics",
    590: "dfir-forensics", 591: "dfir-forensics", 592: "malware-analysis",
    593: "dfir-forensics", 594: "dfir-forensics", 595: "dfir-forensics",
    596: "dfir-forensics", 597: "dfir-forensics", 598: "runtime-security",
    599: "runtime-security",
    600: "security-ops",
    601: "e-commerce", 602: "e-commerce", 603: "e-commerce", 604: "e-commerce",
    605: "e-commerce", 606: "e-commerce", 607: "e-commerce", 608: "e-commerce",
    609: "e-commerce", 610: "e-commerce",
    611: "baas-cms", 612: "baas-cms", 613: "baas-cms", 614: "baas-cms",
    615: "baas-cms",
    626: "api-spec", 627: "api-spec", 628: "api-spec", 629: "api-spec",
    630: "api-spec", 631: "api-spec", 632: "api-spec", 633: "api-spec",
    634: "api-spec", 635: "api-spec", 636: "api-spec", 637: "api-spec",
    638: "api-spec", 639: "api-spec", 640: "api-spec",
    641: "test-automation", 642: "test-automation",
    643: "e-commerce", 644: "e-commerce", 645: "e-commerce", 646: "e-commerce",
    647: "e-commerce", 648: "e-commerce", 649: "e-commerce", 650: "e-commerce",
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
_MANUAL: dict | None = None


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


def _manual() -> dict:
    global _MANUAL
    if _MANUAL is None:
        _MANUAL = _load_json(MANUAL_FILE, "aliases")
    return _MANUAL


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk["full_name"],
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "archived": chk.get("archived", False),
                "default_branch": chk.get("default_branch", "main")}
    alias = _manual().get(str(num)) or _aliases().get(str(num)) or {}
    if alias.get("slug"):
        return {"num": num, "how": "alias", "slug": alias["slug"],
                "license": alias.get("license", "NOASSERTION"),
                "size_kb": alias.get("size_kb", 0),
                "archived": alias.get("archived", False),
                "default_branch": alias.get("default_branch", "main"),
                "listed_as": alias.get("listed_as", "")}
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


def tool_user_batch_650d(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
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
           "domain_for", "sections", "status", "missing", "tool_user_batch_650d"]
