"""Hassan's seventh repo list (#1-#920, 2026-12-10) — exact, never renumbered.

Source of truth:

    brain/data/empire_user_list_920.txt      num|owner/repo[|flag]

Flags: ``q`` = the user wrote "check karo" (or gave a corrected "no -> ..."
URL), so the slug is resolved but upstream identity still needs verification;
``x`` = no open-source GitHub repo to integrate (closed source, not on GitHub,
a duplicate of another row, or already integrated in an earlier batch).  Rows
marked ``x`` keep their number so the list can never be renumbered.

This module never invents a repo and never merges numbers.

Public API:
    rows() / by_num() / by_slug() / sections()
    repo_rows() / status() / missing() / tool_user_batch_920()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_920.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 920
LIST_ID = "920"

# Domain per numbered section of the user's list (inclusive ranges, 1..920).
# Anything outside a range falls back to "general".
SECTION_RANGES = (
    (1, 10, "hpc"),
    (11, 15, "profiling"),
    (16, 17, "sparse-solver"),
    (18, 21, "graph-partitioning"),
    (22, 26, "cfd"),
    (29, 35, "coastal-hydro"),
    (37, 37, "cfd"),
    (38, 40, "materials-md"),
    (41, 53, "weather-climate"),
    (54, 66, "astronomy"),
    (67, 67, "gnss"),
    (68, 109, "bioinformatics"),
    (110, 114, "workflow-orchestration"),
    (116, 116, "bioinformatics"),
    (117, 123, "cheminformatics"),
    (124, 149, "materials-md"),
    (150, 162, "physics-engine"),
    (163, 164, "ecs"),
    (165, 178, "rl-library"),
    (179, 180, "rl-environment"),
    (182, 183, "simulation"),
    (184, 187, "planning"),
    (188, 189, "neuro-symbolic"),
    (190, 195, "time-series"),
    (196, 199, "statistics"),
    (200, 201, "vector-search"),
    (202, 202, "data-validation"),
    (203, 223, "text-analytics"),
    (224, 242, "document-ai"),
    (243, 254, "rag-graph"),
    (255, 259, "multi-agent"),
    (261, 262, "browser-automation"),
    (265, 268, "browser-automation"),
    (269, 272, "web-extract"),
    (273, 278, "attack-surface"),
    (279, 282, "secrets-scan"),
    (283, 290, "datasets"),
    (291, 293, "synthetic-data"),
    (294, 302, "vector-search"),
    (303, 309, "graph-database"),
    (310, 314, "database"),
    (315, 318, "messaging"),
    (319, 322, "industrial-scada"),
    (323, 323, "messaging"),
    (324, 327, "osint"),
    (328, 328, "network-ops"),
    (329, 331, "attack-surface"),
    (332, 333, "kubernetes"),
    (334, 336, "rule-engine"),
    (337, 338, "runtime-security"),
    (339, 341, "code-quality"),
    (342, 348, "dfir-forensics"),
    (349, 355, "secrets-crypto"),
    (356, 369, "dns-proxy"),
    (370, 372, "dns-server"),
    (375, 375, "self-hosting"),
    (376, 386, "identity-access"),
    (387, 387, "secrets-crypto"),
    (388, 401, "os-kernel"),
    (403, 405, "backup-storage"),
    (407, 419, "dev-toolchain"),
    (420, 460, "web-framework"),
    (461, 462, "design-system"),
    (463, 473, "desktop-app"),
    (474, 494, "game-engine"),
    (495, 501, "post-training-rl"),
    (502, 502, "mlops-platform"),
    (503, 507, "compute-accel"),
    (508, 514, "inference-serving"),
    (515, 521, "mlops-platform"),
    (522, 533, "container-build"),
    (535, 535, "self-hosting"),
    (536, 538, "analytics"),
    (539, 543, "data-platform"),
    (544, 552, "observability"),
    (553, 556, "profiling"),
    (558, 559, "statistics"),
    (560, 563, "load-testing"),
    (564, 575, "config-cli"),
    (576, 576, "desktop-app"),
    (579, 579, "config-cli"),
    (580, 585, "web-browser"),
    (586, 587, "docs-tooling"),
    (588, 590, "code-intel"),
    (591, 593, "config-cli"),
    (594, 595, "trading-infra"),
    (597, 597, "clinical-informatics"),
    (600, 600, "clinical-informatics"),
    (603, 603, "secrets-crypto"),
    (604, 604, "lms-platform"),
    (605, 607, "assessment-tool"),
    (608, 612, "self-hosting"),
    (614, 620, "music-library"),
    (621, 622, "audio"),
    (623, 628, "home-automation"),
    (629, 633, "chain-client"),
    (634, 638, "chain-node"),
    (639, 644, "chain-platform"),
    (645, 646, "defi-protocol"),
    (649, 650, "test-automation"),
    (654, 673, "js-toolchain"),
    (674, 675, "self-hosting"),
    (676, 684, "self-hosting"),
    (691, 697, "design-system"),
    (699, 699, "i18n"),
    (700, 700, "self-hosting"),
    (702, 702, "graphql-api"),
    (705, 705, "api-codegen"),
    (713, 716, "self-hosting"),
    (720, 730, "templating"),
    (733, 749, "test-automation"),
    (750, 757, "workflow-orchestration"),
    (763, 774, "attack-surface"),
    (776, 776, "resilience"),
    (786, 794, "observability"),
    (810, 824, "observability"),
    (831, 839, "self-hosting"),
    (849, 854, "catalog-registry"),
    (856, 857, "self-hosting"),
    (899, 899, "identity-access"),
    (911, 914, "self-hosting"),
)

# Explicit per-row corrections where the section default is wrong for the repo.
DOMAIN_OVERRIDE = {
    4: "sparse-solver", 5: "sparse-solver", 6: "sparse-solver",
    11: "profiling", 12: "profiling", 13: "profiling", 14: "profiling",
    15: "profiling",
    131: "materials-md", 132: "materials-md",
    134: "quantum-chemistry", 135: "quantum-chemistry", 136: "quantum-chemistry",
    137: "quantum-chemistry", 138: "quantum-chemistry", 139: "quantum-chemistry",
    140: "quantum-chemistry", 141: "quantum-chemistry", 143: "quantum-chemistry",
    144: "quantum-chemistry", 145: "materials-md", 146: "materials-md",
    149: "materials-md", 162: "physics-engine",
    180: "rl-environment",
    202: "data-validation",
    223: "text-analytics",
    238: "document-ai", 241: "document-ai", 242: "document-ai",
    252: "self-hosting", 254: "rag-graph",
    262: "browser-automation",
    328: "network-ops",
    536: "analytics", 538: "analytics",
    576: "desktop-app", 580: "web-browser", 581: "web-browser",
    582: "web-browser", 583: "web-browser", 584: "web-browser",
    586: "docs-tooling", 587: "docs-tooling",
    588: "code-intel", 589: "code-intel", 590: "code-intel",
    594: "trading-infra", 595: "trading-infra",
    614: "music-library", 616: "music-library", 617: "music-library",
    618: "music-library", 619: "music-library", 620: "music-library",
    621: "audio", 622: "audio",
    649: "test-automation", 650: "test-automation",
    654: "js-toolchain",
    655: "test-automation", 656: "test-automation", 657: "test-automation",
    658: "test-automation",
    674: "self-hosting", 675: "self-hosting", 676: "self-hosting",
    677: "self-hosting", 678: "self-hosting", 679: "self-hosting",
    680: "self-hosting", 681: "self-hosting", 683: "self-hosting",
    684: "self-hosting",
    691: "design-system", 692: "design-system", 693: "design-system",
    694: "design-system", 695: "design-system", 696: "design-system",
    697: "web-framework",
    699: "i18n", 700: "self-hosting",
    702: "graphql-api", 705: "api-codegen",
    713: "self-hosting", 714: "self-hosting", 715: "self-hosting",
    716: "self-hosting",
    720: "templating", 721: "templating", 722: "templating", 723: "templating",
    724: "templating", 725: "templating", 726: "templating", 727: "templating",
    728: "templating", 730: "templating",
    743: "test-automation", 745: "test-automation", 746: "test-automation",
    747: "test-automation",
    750: "workflow-orchestration", 751: "workflow-orchestration",
    752: "workflow-orchestration", 753: "workflow-orchestration",
    754: "workflow-orchestration", 755: "workflow-orchestration",
    757: "workflow-orchestration",
    763: "attack-surface", 764: "attack-surface", 766: "attack-surface",
    770: "attack-surface", 771: "attack-surface", 772: "attack-surface",
    773: "attack-surface", 774: "attack-surface",
    776: "resilience",
    786: "observability", 791: "observability", 792: "observability",
    793: "observability", 794: "observability",
    810: "observability", 813: "observability", 814: "observability",
    815: "observability", 816: "observability", 818: "observability",
    819: "observability", 820: "observability", 823: "observability",
    831: "self-hosting", 832: "self-hosting", 834: "self-hosting",
    839: "self-hosting",
    849: "catalog-registry", 850: "catalog-registry",
    853: "catalog-registry", 854: "catalog-registry",
    856: "self-hosting", 857: "self-hosting",
    899: "identity-access",
    911: "self-hosting", 913: "self-hosting", 914: "self-hosting",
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
        rows.append({"num": num, "slug": parts[1], "flag": parts[2]})
    return rows


_ROWS: List[Dict[str, Any]] | None = None


def rows() -> List[Dict[str, Any]]:
    global _ROWS
    if _ROWS is None:
        _ROWS = load_list()
    return [dict(r) for r in _ROWS]


def repo_rows() -> List[Dict[str, Any]]:
    """Rows that name a real repo (flag != 'x' and slug != '-')."""
    return [r for r in rows() if r["slug"] not in ("", "-") and r["flag"] != "x"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    return {r["slug"].lower(): r for r in repo_rows()}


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
    present = [r for r in rr if r["slug"].lower() in known]
    return {
        "list": LIST_ID,
        "rows": len(rows()),
        "repo_rows": len(rr),
        "flagged_verify": sum(1 for r in rr if r["flag"] == "q"),
        "no_repo_rows": sum(1 for r in rows() if r["slug"] in ("", "-")),
        "in_manifest": len(present),
        "missing_from_manifest": len(rr) - len(present),
    }


def missing() -> List[Dict[str, Any]]:
    """Rows whose repo is not in the manifest yet."""
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    return [r for r in repo_rows() if r["slug"].lower() not in known]


def tool_user_batch_920(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | missing | domain."""
    act = str(action or "status").strip().lower()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "domain":
        num = int(kwargs.get("num") or 0)
        return {"ok": True, "num": num, "domain": domain_for(num)}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "DOMAIN_OVERRIDE",
           "rows", "repo_rows", "by_num", "by_slug", "domain_for", "sections",
           "status", "missing", "tool_user_batch_920"]
