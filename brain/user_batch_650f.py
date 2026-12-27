"""Hassan's frameworks list (#1-#650, 2026-12-10) — exact, never renumbered.

Source of truth: `brain/data/empire_user_list_650f.txt` (num|owner/repo[|flag]).

The ID is ``650F`` because four other 650-row lists already live in this
workspace (650, 650b, 650c, 650d); the row numbers are Hassan's, untouched.

Public API:
    rows() / repo_rows() / by_num() / by_slug()
    domain_for(num) / sections() / status() / missing()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650f.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650F"

# Domain per numbered section of the user's list (inclusive ranges).
SECTION_RANGES = (
    (1, 16, "web-framework"),
    (17, 17, "web-extract"),
    (18, 18, "browser-automation"),
    (19, 21, "image"),
    (22, 23, "task-queue"),
    (24, 25, "data-cli"),
    (26, 26, "config-cli"),
    (27, 28, "data-validation"),
    (29, 29, "data-validation"),
    (30, 30, "api-spec"),
    (31, 31, "templating"),
    (32, 35, "web-framework"),
    (36, 37, "dev-toolchain"),
    (38, 38, "inference-serving"),
    (39, 39, "database"),
    (40, 40, "rtc-media"),
    (41, 42, "self-hosting"),
    (43, 43, "data-cli"),
    (44, 44, "docs-tooling"),
    (45, 45, "docs-tooling"),
    (46, 46, "image"),
    (47, 48, "data-platform"),
    (49, 49, "docs-tooling"),
    (50, 50, "payments-ledger"),
    (51, 60, "web-framework"),
    (61, 61, "vcs-release"),
    (62, 62, "data-cli"),
    (63, 63, "payments-ledger"),
    (64, 65, "data-validation"),
    (66, 66, "database"),
    (67, 68, "rtc-media"),
    (69, 70, "task-queue"),
    (71, 82, "web-framework"),
    (83, 84, "web-framework"),
    (85, 86, "graphql-api"),
    (87, 87, "identity-access"),
    (88, 88, "secrets-crypto"),
    (89, 89, "resilience"),
    (90, 92, "inference-serving"),
    (93, 93, "rtc-media"),
    (94, 96, "database"),
    (97, 99, "database"),
    (100, 100, "http-client"),
    (101, 107, "web-framework"),
    (108, 108, "resilience"),
    (109, 109, "observability"),
    (110, 112, "web-framework"),
    (113, 113, "task-queue"),
    (114, 115, "web-framework"),
    (116, 116, "i18n"),
    (117, 118, "observability"),
    (119, 120, "web-framework"),
    (121, 126, "database"),
    (127, 128, "image"),
    (129, 130, "i18n"),
    (131, 132, "datetime"),
    (133, 136, "datetime"),
    (137, 141, "data-cli"),
    (142, 149, "markdown-render"),
    (150, 150, "datetime"),
    (151, 154, "config-cli"),
    (155, 166, "web-framework"),
    (167, 173, "database"),
    (174, 175, "messaging"),
    (176, 176, "messaging"),
    (177, 177, "messaging"),
    (178, 180, "task-queue"),
    (181, 181, "config-format"),
    (182, 187, "self-hosting"),
    (188, 190, "api-codegen"),
    (191, 192, "messaging"),
    (193, 194, "config-format"),
    (195, 195, "web-framework"),
    (196, 196, "http-client"),
    (197, 197, "api-codegen"),
    (198, 198, "data-validation"),
    (199, 199, "scheduling"),
    (200, 200, "config-cli"),
    (201, 203, "compute-accel"),
    (204, 204, "web-framework"),
    (205, 208, "templating"),
    (209, 209, "database"),
    (210, 211, "math-symbolic"),
    (212, 212, "graph-analytics"),
    (213, 213, "inference-serving"),
    (214, 216, "model-family"),
    (217, 217, "data-platform"),
    (218, 220, "database"),
    (221, 224, "messaging"),
    (225, 231, "http-client"),
    (232, 236, "config-cli"),
    (237, 240, "dev-toolchain"),
    (241, 241, "test-automation"),
    (242, 243, "supply-chain"),
    (244, 250, "http-client"),
    (251, 261, "web-framework"),
    (262, 262, "resilience"),
    (263, 264, "data-validation"),
    (265, 265, "config-format"),
    (266, 274, "dev-toolchain"),
    (275, 276, "identity-access"),
    (277, 277, "payments-ledger"),
    (278, 278, "rtc-media"),
    (279, 283, "messaging"),
    (284, 284, "compiler"),
    (285, 285, "web-framework"),
    (286, 286, "desktop-app"),
    (287, 289, "compute-accel"),
    (290, 290, "config-format"),
    (291, 292, "image"),
    (293, 294, "profiling"),
    (295, 298, "web-framework"),
    (299, 300, "desktop-app"),
    (301, 305, "data-platform"),
    (306, 309, "database"),
    (310, 311, "graph-analytics"),
    (312, 327, "statistics"),
    (328, 344, "ml-framework"),
    (345, 350, "data-profiling"),
    (351, 364, "database"),
    (365, 368, "database"),
    (369, 369, "database"),
    (370, 378, "messaging"),
    (379, 387, "vector-search"),
    (388, 391, "database"),
    (392, 400, "database"),
    (401, 406, "observability"),
    (407, 412, "kubernetes"),
    (413, 414, "kubernetes"),
    (415, 417, "supply-chain"),
    (418, 424, "self-hosting"),
    (425, 426, "kubernetes"),
    (427, 429, "kubernetes"),
    (430, 431, "kubernetes"),
    (432, 437, "self-hosting"),
    (438, 438, "dev-toolchain"),
    (439, 439, "secrets-scan"),
    (440, 440, "secrets-crypto"),
    (441, 441, "identity-access"),
    (442, 442, "identity-access"),
    (443, 450, "supply-chain"),
    (451, 460, "attack-surface"),
    (461, 471, "security-ops"),
    (472, 489, "dfir-forensics"),
    (490, 500, "security-ops"),
    (501, 515, "payments-ledger"),
    (516, 537, "self-hosting"),
    (538, 550, "self-hosting"),
    (551, 559, "messaging"),
    (560, 562, "feed-monitor"),
    (563, 568, "web-extract"),
    (569, 579, "workflow-orchestration"),
    (580, 580, "workflow-orchestration"),
    (581, 588, "test-automation"),
    (589, 594, "test-automation"),
    (595, 597, "load-testing"),
    (598, 600, "test-automation"),
    (601, 612, "self-hosting"),
    (613, 616, "self-hosting"),
    (617, 619, "self-hosting"),
    (620, 622, "self-hosting"),
    (623, 626, "self-hosting"),
    (627, 629, "database"),
    (630, 635, "database"),
    (636, 637, "self-hosting"),
    (638, 639, "industrial-scada"),
    (640, 641, "industrial-scada"),
    (642, 644, "os-kernel"),
    (645, 646, "self-hosting"),
    (647, 650, "self-hosting"),
)

DOMAIN_OVERRIDE: Dict[int, str] = {
    69: "task-queue", 70: "task-queue",
    116: "i18n", 117: "observability",
    119: "web-framework", 120: "web-framework",
    181: "config-format",
    199: "scheduling",
    213: "inference-serving",
    241: "test-automation",
    244: "http-client", 245: "web-framework", 246: "web-framework",
    247: "database", 248: "database", 249: "http-client", 250: "messaging",
    262: "resilience", 263: "data-validation", 264: "data-validation",
    265: "config-format",
    275: "identity-access", 276: "identity-access",
    284: "compiler",
    290: "config-format",
    301: "data-platform", 302: "data-platform", 303: "data-platform",
    304: "data-platform", 305: "data-platform",
    306: "database", 307: "database", 308: "database", 309: "inference-serving",
    310: "graph-analytics", 311: "graph-analytics",
    369: "database",
    388: "database", 389: "database", 390: "database", 391: "web-extract",
    392: "database", 393: "database", 394: "database", 395: "database",
    396: "database", 397: "database", 398: "database", 399: "kubernetes",
    400: "self-hosting",
    401: "observability", 402: "observability", 403: "observability",
    404: "observability", 405: "observability", 406: "observability",
    430: "dns-server", 431: "database",
    501: "payments-ledger", 502: "payments-ledger",
    551: "messaging", 560: "messaging", 561: "messaging", 562: "messaging",
    569: "workflow-orchestration", 570: "workflow-orchestration",
    571: "workflow-orchestration", 572: "workflow-orchestration",
    573: "workflow-orchestration", 574: "workflow-orchestration",
    575: "workflow-orchestration", 576: "workflow-orchestration",
    577: "workflow-orchestration", 578: "workflow-orchestration",
    579: "workflow-orchestration", 580: "workflow-orchestration",
    589: "test-automation", 590: "test-automation", 591: "test-automation",
    592: "test-automation", 593: "test-automation", 594: "test-automation",
    598: "test-automation", 599: "test-automation", 600: "test-automation",
    638: "industrial-scada", 639: "industrial-scada",
    640: "industrial-scada", 641: "industrial-scada",
    642: "os-kernel", 643: "os-kernel", 644: "os-kernel",
}


def load_list(path: Path | None = None) -> List[Dict[str, Any]]:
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
    return [r for r in rows() if r["slug"] not in ("", "-") and r["flag"] != "x"]


def by_num() -> Dict[int, Dict[str, Any]]:
    return {r["num"]: r for r in rows()}


def by_slug() -> Dict[str, Dict[str, Any]]:
    return {r["slug"].lower(): r for r in repo_rows()}


def domain_for(num: int) -> str:
    if num in DOMAIN_OVERRIDE:
        return DOMAIN_OVERRIDE[num]
    for lo, hi, domain in SECTION_RANGES:
        if lo <= num <= hi:
            return domain
    return "general"


def sections() -> List[Dict[str, Any]]:
    return [{"from": lo, "to": hi, "domain": domain,
             "repos": sum(1 for r in repo_rows() if lo <= r["num"] <= hi)}
            for lo, hi, domain in SECTION_RANGES]


def status() -> Dict[str, Any]:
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
    try:
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    except Exception:
        manifest = []
    known = {str(s.get("slug", "")).lower() for s in manifest if isinstance(s, dict)}
    return [r for r in repo_rows() if r["slug"].lower() not in known]


def tool_user_batch_650f(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
    """Registry entry: status | sections | missing | resolve <num>.

    Read-only. Har row ka repo + domain batata hai; jo missing hai use chhupata
    nahi. Number badalna kabhi nahi — list ka aakhri sach yahi hai.
    """
    act = str(action or "status").strip().lower()
    if act == "sections":
        return {"ok": True, "sections": sections()}
    if act == "missing":
        rows_ = missing()
        return {"ok": True, "count": len(rows_), "rows": rows_[:200]}
    if act == "resolve":
        num = int(kwargs.get("num") or 0)
        row = by_num().get(num)
        if not row:
            return {"ok": False, "error": "row %d not in this list (1-%d)" % (num, EXPECTED_COUNT)}
        return {"ok": True, "num": num, "slug": row["slug"],
                "domain": domain_for(num), "flag": row["flag"],
                "resolution": "direct" if row["slug"] not in ("", "-") else "none"}
    return {"ok": True, **status()}


__all__ = ["EXPECTED_COUNT", "LIST_ID", "SECTION_RANGES", "DOMAIN_OVERRIDE",
           "rows", "repo_rows", "by_num", "by_slug", "domain_for", "sections",
           "status", "missing", "tool_user_batch_650f"]
