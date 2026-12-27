"""Hassan's "-pro" repo list (#1-#650p, 2026-12-18) — one row at a time.

Source of truth:

    brain/data/empire_user_list_650p.txt          num|owner/repo[|flag]
    brain/data/empire_batch_650p_url_check.json   GitHub answer per row
    brain/data/empire_batch_650p_aliases.json     verified owner-move resolutions

The list itself is immutable.  What the user's "-pro" suffix means is a fact,
not an opinion, and this module refuses to hide either side of it:

1. 649 of the 650 slugs as written do not exist on GitHub — the suffix was
   appended by hand, so `scripts/verify_lesson_650p_urls.py` probes the
   written slug *and* the mechanically-stripped one (plus dotted variants).
2. 13 further rows have no repo under that name at all; their real home was
   found with the GitHub search API and re-verified with a 200
   (`scripts/resolve_lesson_650p_aliases.py`).  An unverified guess is dropped,
   never integrated.

So every row is exactly one of:

    direct — the slug as written exists
    alias  — the written slug is 404, a verified real repo was resolved
    none   — no upstream GitHub repo could be verified (reported, not invented)

Public API:
    rows() / repo_rows() / by_num() / by_slug() / sections()
    domain_for(num) / status() / missing() / unresolved()
    tool_user_batch_650p()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650p.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650p_aliases.json"

EXPECTED_COUNT = 650
LIST_ID = "650p"

# Domain per numbered section.  Every domain named here already exists in
# `brain.empire_repos.DOMAIN_OPS` — this batch adds vocabulary, not engines.
SECTION_RANGES = (
    (1, 12, "agent-sdk"),
    (13, 14, "ui-components"),
    (15, 15, "agent-sdk"),
    (16, 16, "agent-workflow"),
    (17, 17, "ui-components"),
    (18, 22, "multi-agent"),
    (23, 26, "browser-automation"),
    (27, 30, "computer-use"),
    (31, 43, "agent-harness"),
    (44, 46, "sandbox-runtime"),
    (47, 50, "ai-gateway"),
    (51, 53, "rag-graph"),
    (54, 62, "rag-graph"),
    (63, 67, "memory"),
    (68, 69, "rag-graph"),
    (70, 72, "graph-database"),
    (73, 77, "vector-search"),
    (78, 82, "search-engine"),
    (83, 84, "benchmark"),
    (85, 89, "observability"),
    (90, 90, "ai-gateway"),
    (91, 98, "llm-security"),
    (99, 100, "prompt-optimization"),
    (101, 112, "web-framework-python"),
    (113, 113, "graphql-api"),
    (114, 114, "orm-migration"),
    (115, 116, "http-client"),
    (117, 117, "data-validation"),
    (118, 121, "terminal-shell"),
    (122, 124, "dev-toolchain"),
    (125, 125, "test-automation"),
    (126, 126, "code-quality"),
    (127, 128, "web-framework-python"),
    (129, 131, "task-queue"),
    (132, 134, "web-extract"),
    (135, 135, "agent-sdk"),
    (136, 140, "data-validation"),
    (141, 144, "python-packaging"),
    (145, 146, "code-quality"),
    (147, 147, "profiling"),
    (148, 148, "data-synthesis"),
    (149, 150, "datetime"),
    (151, 152, "scheduling"),
    (153, 153, "storage-virtualization"),
    (154, 154, "dataframe"),
    (155, 159, "dataframe"),
    (160, 162, "data-validation"),
    (163, 165, "data-profiling"),
    (166, 167, "anomaly-detection"),
    (168, 170, "recommender-systems"),
    (171, 172, "http-client"),
    (173, 174, "data-validation"),
    (175, 175, "api-contract"),
    (176, 181, "web-framework"),
    (182, 183, "identity-access"),
    (184, 188, "ui-framework"),
    (189, 189, "web-animation"),
    (190, 190, "css-framework"),
    (191, 191, "design-system"),
    (192, 192, "ui-components"),
    (193, 193, "icon-library"),
    (194, 194, "data-viz"),
    (195, 195, "web-3d"),
    (196, 197, "diagramming"),
    (198, 198, "messaging"),
    (199, 200, "email-server"),
    (201, 201, "image"),
    (202, 206, "rich-text-editor"),
    (207, 207, "scheduling"),
    (208, 208, "datetime"),
    (209, 209, "secrets-crypto"),
    (210, 210, "data-synthesis"),
    (211, 211, "test-automation"),
    (212, 219, "frontend-framework"),
    (220, 226, "mobile-framework"),
    (227, 230, "test-automation"),
    (231, 231, "design-system"),
    (232, 233, "code-quality"),
    (234, 234, "js-toolchain"),
    (235, 236, "js-build"),
    (237, 240, "orm-migration"),
    (241, 244, "web-framework-go"),
    (245, 246, "config-cli"),
    (247, 248, "orm-migration"),
    (249, 251, "web-framework-go"),
    (252, 252, "database"),
    (253, 253, "messaging"),
    (254, 254, "data-platform"),
    (255, 255, "data-validation"),
    (256, 256, "secrets-crypto"),
    (257, 257, "scheduling"),
    (258, 259, "task-queue"),
    (260, 260, "api-contract"),
    (261, 261, "serialization"),
    (262, 262, "go-ecosystem"),
    (263, 264, "terminal-shell"),
    (265, 265, "async-runtime"),
    (266, 267, "web-framework-rust"),
    (268, 268, "serialization"),
    (269, 270, "database"),
    (271, 271, "orm-migration"),
    (272, 272, "observability"),
    (273, 273, "rust-ecosystem"),
    (274, 276, "database"),
    (277, 277, "dataframe"),
    (278, 279, "ml-framework"),
    (280, 280, "code-quality"),
    (281, 281, "monitoring"),
    (282, 283, "editor-ide"),
    (284, 284, "dev-toolchain"),
    (285, 285, "test-automation"),
    (286, 286, "secrets-scan"),
    (287, 287, "http-client"),
    (288, 288, "network-ops"),
    (289, 289, "crypto-lib"),
    (290, 290, "templating"),
    (291, 292, "math-symbolic"),
    (293, 293, "graph-analytics"),
    (294, 295, "ml-framework"),
    (296, 296, "desktop-app"),
    (297, 298, "frontend-framework"),
    (299, 300, "database"),
    (301, 301, "go-ecosystem"),
    (302, 302, "identity-access"),
    (303, 304, "web-framework-go"),
    (305, 305, "database"),
    (306, 306, "scheduling"),
    (307, 308, "web-framework-go"),
    (309, 309, "serialization"),
    (310, 310, "terminal-shell"),
    (311, 311, "web-framework-jvm"),
    (312, 312, "identity-access"),
    (313, 313, "orm-migration"),
    (314, 314, "network-ops"),
    (315, 317, "web-framework-jvm"),
    (318, 319, "orm-migration"),
    (320, 320, "test-automation"),
    (321, 321, "serialization"),
    (322, 323, "http-client"),
    (324, 325, "resilience"),
    (326, 326, "dev-toolchain"),
    (327, 329, "test-automation"),
    (330, 330, "observability"),
    (331, 331, "dev-toolchain"),
    (332, 332, "secrets-crypto"),
    (333, 333, "compiler"),
    (334, 334, "web-framework-jvm"),
    (335, 335, "orm-migration"),
    (336, 336, "dependency-graph"),
    (337, 337, "image"),
    (338, 338, "async-runtime"),
    (339, 343, "web-framework-ruby-php"),
    (344, 344, "identity-access"),
    (345, 345, "backup-storage"),
    (346, 346, "media-libs"),
    (347, 347, "code-quality"),
    (348, 348, "container-build"),
    (349, 350, "web-framework-ruby-php"),
    (351, 351, "dashboard-app"),
    (352, 352, "frontend-framework"),
    (353, 353, "baas-cms"),
    (354, 354, "image"),
    (355, 355, "dataframe"),
    (356, 356, "office-docs"),
    (357, 357, "fintech"),
    (358, 358, "web-framework-ruby-php"),
    (359, 359, "task-queue"),
    (360, 361, "web-framework-ruby-php"),
    (362, 366, "baas-cms"),
    (367, 370, "docs-tooling"),
    (371, 371, "database"),
    (372, 372, "database"),
    (373, 373, "database"),
    (374, 374, "database"),
    (375, 375, "database"),
    (376, 376, "database"),
    (377, 378, "database"),
    (379, 379, "database"),
    (380, 380, "database"),
    (381, 381, "data-platform"),
    (382, 382, "time-series"),
    (383, 384, "time-series"),
    (385, 385, "graph-database"),
    (386, 387, "vector-search"),
    (388, 388, "rag-graph"),
    (389, 390, "vector-search"),
    (391, 394, "search-engine"),
    (395, 395, "search-engine"),
    (396, 398, "data-platform"),
    (399, 401, "messaging"),
    (402, 402, "data-platform"),
    (403, 405, "observability"),
    (406, 406, "messaging"),
    (407, 407, "dashboard-app"),
    (408, 408, "task-queue"),
    (409, 409, "scheduling"),
    (410, 410, "task-queue"),
    (411, 413, "cloud-storage"),
    (414, 418, "data-platform"),
    (419, 420, "data-platform"),
    (421, 425, "workflow-orchestration"),
    (426, 429, "bi-analytics"),
    (430, 431, "dashboard-app"),
    (432, 433, "notebook"),
    (434, 434, "bi-analytics"),
    (435, 438, "data-platform"),
    (439, 439, "cloud-storage"),
    (440, 440, "catalog-registry"),
    (441, 443, "container-build"),
    (444, 445, "kubernetes"),
    (446, 447, "cicd-pipeline"),
    (448, 450, "network-ops"),
    (451, 451, "pki-ca"),
    (452, 452, "kubernetes"),
    (453, 460, "observability"),
    (461, 462, "monitoring"),
    (463, 463, "catalog-registry"),
    (464, 465, "kubernetes"),
    (466, 469, "iac-terraform"),
    (470, 473, "iac-terraform"),
    (474, 474, "secrets-crypto"),
    (475, 475, "supply-chain"),
    (476, 476, "vuln-management"),
    (477, 477, "supply-chain"),
    (478, 478, "secrets-scan"),
    (479, 483, "security-ops"),
    (484, 485, "edr-telemetry"),
    (486, 493, "identity-access"),
    (494, 495, "vuln-lab"),
    (496, 496, "security-ops"),
    (497, 497, "supply-chain"),
    (498, 499, "compliance-audit"),
    (500, 500, "runtime-security"),
    (501, 506, "kubernetes"),
    (507, 509, "kubernetes"),
    (510, 510, "secrets-crypto"),
    (511, 517, "payments-ledger"),
    (518, 518, "trading-infra"),
    (519, 519, "quant-finance"),
    (520, 521, "trading-infra"),
    (522, 523, "quant-finance"),
    (524, 527, "accounting"),
    (528, 528, "e-invoicing-tax"),
    (529, 529, "accounting"),
    (530, 532, "erp-suite"),
    (533, 538, "e-commerce"),
    (539, 542, "crm-helpdesk"),
    (543, 543, "scheduling"),
    (544, 544, "e-commerce"),
    (545, 546, "email-marketing"),
    (547, 550, "telecom-oss"),
    (551, 555, "rtc-media"),
    (556, 558, "telecom-oss"),
    (559, 559, "asr-speech"),
    (560, 562, "voice-stack"),
    (563, 564, "asr-speech"),
    (565, 565, "voice-stack"),
    (566, 567, "asr-speech"),
    (568, 571, "notification"),
    (572, 572, "email-server"),
    (573, 578, "messaging"),
    (579, 580, "workflow-orchestration"),
    (581, 581, "home-automation"),
    (582, 585, "iot-home"),
    (586, 589, "embedded-firmware"),
    (590, 592, "autonomy-stack"),
    (593, 593, "network-ops"),
    (594, 597, "robotics-middleware"),
    (598, 598, "simulation"),
    (599, 600, "robotics-middleware"),
    (601, 601, "game-engine"),
    (602, 602, "3d-cad"),
    (603, 603, "3d-reconstruction"),
    (604, 604, "media-libs"),
    (605, 605, "video-editing"),
    (606, 606, "self-hosting"),
    (607, 607, "photo-management"),
    (608, 608, "document-ai"),
    (609, 609, "self-hosting"),
    (610, 611, "notes"),
    (612, 612, "dashboard-app"),
    (613, 621, "geo-spatial"),
    (622, 622, "geo-spatial"),
    (623, 624, "3d-cad"),
    (625, 625, "bim-plm"),
    (626, 626, "cfd"),
    (627, 627, "simulation"),
    (628, 628, "cheminformatics"),
    (629, 629, "bioinformatics"),
    (630, 630, "single-cell"),
    (631, 631, "image"),
    (632, 632, "workflow-orchestration"),
    (633, 634, "astro-science"),
    (635, 635, "astronomy"),
    (636, 637, "optimization"),
    (638, 638, "hpc"),
    (639, 640, "mlops-platform"),
    (641, 645, "clinical-informatics"),
    (646, 648, "lms-platform"),
    (649, 649, "learning-science"),
    (650, 650, "self-hosting"),
)

# Rows where the section default is wrong for the actual project.
DOMAIN_OVERRIDE: Dict[int, str] = {
    15: "agent-sdk",          # mastra — agent framework
    30: "agent-sdk",          # TaskWeaver — code-first agent
    83: "benchmark",          # ragas — eval harness
    84: "benchmark",          # deepeval
    90: "ai-gateway",         # portkey gateway
    99: "prompt-optimization",   # dspy
    100: "prompt-optimization",  # textgrad
    134: "web-extract",       # beautifulsoup — HTML parsing
    154: "dataframe",         # joblib — pipeline serialisation
    166: "anomaly-detection",
    168: "recommender-systems",
    169: "recommender-systems",
    170: "recommender-systems",
    198: "messaging",         # socket.io
    231: "design-system",     # storybook
    254: "data-platform",     # sarama — Kafka client
    324: "resilience",        # resilience4j
    325: "resilience",        # caffeine — cache
    351: "dashboard-app",     # filament — admin panels
    357: "fintech",           # brick/money
    380: "database",          # duckdb-engine — SQLAlchemy dialect
    381: "data-platform",     # trino
    386: "vector-search",     # qdrant cloud
    387: "vector-search",     # milvus lite
    388: "rag-graph",         # verba
    389: "vector-search",     # chroma js client
    390: "vector-search",     # pgvector
    402: "data-platform",     # benthos
    403: "observability",     # vector (telemetry pipeline)
    404: "observability",     # fluent-bit
    405: "data-platform",     # logstash
    407: "dashboard-app",     # asynqmon
    409: "scheduling",        # django-celery-beat
    410: "task-queue",        # pg-boss
    439: "cloud-storage",     # rclone
    463: "catalog-registry",  # backstage
    464: "kubernetes",        # headlamp
    465: "kubernetes",        # k9s
    470: "iac-terraform",     # ansible
    474: "secrets-crypto",    # vault
    485: "edr-telemetry",     # osquery
    501: "kubernetes",        # goldpinger
    502: "kubernetes",        # kured
    503: "kubernetes",        # kueue
    504: "kubernetes",        # coredns
    505: "database",          # etcd
    506: "kubernetes",        # talos
    510: "secrets-crypto",    # sealed-secrets
    544: "e-commerce",        # pretix — ticketing
    549: "telecom-oss",       # plivo
    550: "telecom-oss",       # telnyx
    593: "network-ops",       # meshtastic
    598: "simulation",        # mujoco
    612: "dashboard-app",     # plane — project management
    627: "simulation",        # openmc — reactor simulation
    631: "image",             # napari — image viewer
    632: "workflow-orchestration",  # nextflow
    649: "learning-science",  # anki
    650: "self-hosting",      # awesome-selfhosted
}

# Why two rows genuinely have no upstream GitHub repository.  Written by hand,
# because "none" is a claim about the world and must be explained.
NONE_REASONS: Dict[int, str] = {
    134: ("BeautifulSoup's canonical repository was never on GitHub (it lived on "
          "Launchpad); GitHub only carries unofficial mirrors and forks."),
    392: ("Typesense has no 'demo-movies' repository — the movies showcase ships "
          "inside the docs repo, not as its own project."),
}


def _read_list() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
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
        rows.append({"num": num, "written": parts[1], "flag": parts[2]})
    return rows


def _evidence() -> tuple[Dict[str, Any], Dict[str, Any]]:
    check: Dict[str, Any] = {}
    if CHECK_FILE.exists():
        check = json.loads(CHECK_FILE.read_text(encoding="utf-8")).get("rows", {})
    alias: Dict[str, Any] = {}
    if ALIAS_FILE.exists():
        alias = json.loads(ALIAS_FILE.read_text(encoding="utf-8")).get("aliases", {})
    return check, alias


def rows() -> List[Dict[str, Any]]:
    """Every row, resolved or not, in the user's exact order."""
    check, alias = _evidence()
    out: List[Dict[str, Any]] = []
    for row in _read_list():
        num = row["num"]
        written = row["written"]
        rec = check.get(str(num)) or {}
        resolved = rec.get("resolved") or ""
        how = "none"
        if resolved:
            how = "direct" if resolved.lower() == written.lower() else "alias"
        elif str(num) in alias:
            resolved = alias[str(num)]["slug"]
            how = "alias"
        reason = ""
        if how == "none":
            reason = NONE_REASONS.get(num) or "no upstream GitHub repository could be verified"
        out.append({
            "num": num,
            "written": written,
            "listed": written,
            "slug": resolved if how != "none" else "",
            "flag": row["flag"],
            "how": how,
            "reason": reason,
            "license": (alias.get(str(num)) or {}).get("license") or rec.get("license") or "unverified",
            "size_kb": rec.get("size_kb") or 0,
            "archived": bool(rec.get("archived")),
            "default_branch": rec.get("default_branch") or "main",
            "html_url": rec.get("html_url") or (f"https://github.com/{resolved}" if resolved else ""),
            "description": rec.get("description") or "",
            "status_written": rec.get("status_written") or "",
            "domain": domain_for(num),
        })
    return out


def repo_rows() -> List[Dict[str, Any]]:
    return [r for r in rows() if r["slug"]]


def unresolved() -> List[Dict[str, Any]]:
    return [r for r in rows() if not r["slug"]]


def by_num(num: int) -> Dict[str, Any] | None:
    for row in rows():
        if row["num"] == num:
            return row
    return None


def by_slug(slug: str) -> Dict[str, Any] | None:
    key = slug.strip().lower()
    for row in rows():
        if row["slug"].lower() == key:
            return row
    return None


def domain_for(num: int) -> str:
    if num in DOMAIN_OVERRIDE:
        return DOMAIN_OVERRIDE[num]
    for start, end, domain in SECTION_RANGES:
        if start <= num <= end:
            return domain
    return "general"


def sections() -> List[Dict[str, Any]]:
    return [
        {"from": s, "to": e, "domain": d, "rows": e - s + 1}
        for s, e, d in SECTION_RANGES
    ]


def status() -> Dict[str, Any]:
    all_rows = rows()
    resolved = [r for r in all_rows if r["slug"]]
    unique = {r["slug"].lower() for r in resolved}
    return {
        "list_id": LIST_ID,
        "rows": len(all_rows),
        "resolved_direct": sum(1 for r in all_rows if r["how"] == "direct"),
        "resolved_alias": sum(1 for r in all_rows if r["how"] == "alias"),
        "no_upstream": sum(1 for r in all_rows if r["how"] == "none"),
        "resolved_rows": len(resolved),
        "unique_slugs": len(unique),
        "domains": len({r["domain"] for r in resolved}),
        "as_written_missing": sum(1 for r in all_rows if r["status_written"] == "not-found"),
    }


def missing() -> List[int]:
    """Row numbers whose domain is not registered in the domain vocabulary."""
    from brain import empire_repos as er
    return sorted({r["num"] for r in repo_rows() if r["domain"] not in er.DOMAIN_OPS})


def tool_user_batch_650p(op: str = "status", num: int = 0, limit: int = 25) -> Dict[str, Any]:
    """Registry entry the agent calls for this batch.

    ops:
        status      — counts (rows, direct/alias/none, unique slugs)
        resolve     — one row by number, with its resolution evidence
        unresolved  — the rows that have no verifiable upstream repo
        list        — first `limit` rows with domain and resolution
        domains     — domain histogram
    """
    op = (op or "status").strip().lower()
    if op == "status":
        return {"ok": True, **status()}
    if op == "resolve":
        row = by_num(num) if num else None
        if row is None:
            return {"ok": False, "error": "num not found", "num": num}
        return {"ok": True, **row}
    if op == "unresolved":
        rows_ = unresolved()
        return {"ok": True, "count": len(rows_),
                "rows": [{"num": r["num"], "written": r["written"], "reason": r["reason"]}
                         for r in rows_]}
    if op == "list":
        rows_ = rows()[: max(1, int(limit))]
        return {"ok": True, "count": len(rows_),
                "rows": [{"num": r["num"], "slug": r["slug"] or r["written"],
                          "how": r["how"], "domain": r["domain"]} for r in rows_]}
    if op == "domains":
        hist: Dict[str, int] = {}
        for r in repo_rows():
            hist[r["domain"]] = hist.get(r["domain"], 0) + 1
        return {"ok": True, "count": len(hist),
                "domains": dict(sorted(hist.items(), key=lambda kv: -kv[1]))}
    return {"ok": False, "error": "unknown op", "op": op,
            "known": ["status", "resolve", "unresolved", "list", "domains"]}


__all__ = [
    "LIST_ID", "EXPECTED_COUNT", "SECTION_RANGES", "DOMAIN_OVERRIDE", "NONE_REASONS",
    "rows", "repo_rows", "unresolved", "by_num", "by_slug", "domain_for",
    "sections", "status", "missing", "tool_user_batch_650p",
]
