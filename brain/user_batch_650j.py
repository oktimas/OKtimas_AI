"""Hassan's twelfth repo list (#1-#650, 2026-12-16) — the full-stack corpus.

Exact, never renumbered. Source of truth:

    brain/data/empire_user_list_650j.txt        num|owner/repo[|flag]

What this list actually is (measured, not assumed): 638 of the 650 written
slugs exist on GitHub exactly as typed; 12 do not and are resolved from
`empire_batch_650j_aliases.json` (every alias verified by a real 200; the five
closest-upstream cases are flagged `approximation` because the exact project has
no public repository in this environment).

Domain policy (project rule — reuse before adding): every domain in
SECTION_RANGES already exists in `brain.empire_repos.DOMAIN_OPS`. This batch
adds **no new domain vocabulary**; it reuses the 301 domains the programme
already owns, which is why 522 of the 650 rows needed no new native module at
all — the earlier lists had already integrated those repos.

Public API (same contract as user_batch_650c):
    rows() / repo_rows() / unresolved() / by_num() / by_slug()
    resolution(num) / domain_for(num) / sections() / status() / missing()
    tool_user_batch_650j()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650j.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650j_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650j_aliases.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 650
LIST_ID = "650j"

# Domain per numbered section.  Read the list top to bottom: frameworks, then
# serving, then agent/RAG stacks, then provider SDKs, then the language stacks
# (python/js/go/rust/jvm/php), then infrastructure, data, security, money,
# business apps, comms, devices, engineering and science.
SECTION_RANGES = (
    (1, 18, "ml-framework"),
    (19, 24, "inference-serving"),
    (25, 27, "training-systems"),
    (28, 31, "ml-framework"),
    (32, 40, "agent-sdk"),
    (41, 63, "agent-sdk"),
    (64, 68, "inference-serving"),
    (69, 79, "rag-graph"),
    (80, 86, "memory"),
    (87, 91, "benchmark"),
    (92, 95, "observability"),
    (96, 102, "cloud-sdk"),
    (103, 108, "inference-serving"),
    (109, 116, "training-systems"),
    (117, 120, "dataviz"),
    (121, 141, "web-framework-python"),
    (142, 170, "http-client"),
    (171, 225, "frontend-framework"),
    (226, 245, "workflow-orchestration"),
    (246, 266, "web-framework-go"),
    (267, 280, "rust-ecosystem"),
    (281, 295, "web-framework-jvm"),
    (296, 306, "web-framework-ruby-php"),
    (307, 336, "kubernetes"),
    (337, 347, "iac-terraform"),
    (348, 349, "secrets-scan"),
    (350, 378, "database"),
    (379, 384, "messaging"),
    (385, 398, "network-privacy"),
    (399, 418, "identity-access"),
    (419, 431, "fintech"),
    (432, 445, "e-commerce"),
    (446, 451, "crm-helpdesk"),
    (452, 460, "accounting"),
    (461, 470, "chat-fediverse"),
    (471, 480, "rtc-media"),
    (481, 490, "asr-speech"),
    (491, 508, "iot-home"),
    (509, 516, "robotics-middleware"),
    (517, 520, "game-engine"),
    (521, 529, "video"),
    (530, 545, "notes"),
    (546, 556, "clinical-informatics"),
    (557, 562, "lms-platform"),
    (563, 575, "geo-spatial"),
    (576, 582, "3d-cad"),
    (583, 600, "simulation"),
    (601, 607, "astro-science"),
    (608, 612, "optimization"),
    (613, 621, "mlops-platform"),
    (622, 628, "bi-analytics"),
    (629, 633, "notebook"),
    (634, 650, "terminal-shell"),
)

# Rows where the section default would mislabel the actual project.
DOMAIN_OVERRIDE = {
    1: "ml-framework", 2: "ml-framework", 3: "ml-framework",
    9: "training-systems",      # DeepSpeed — distributed training
    10: "training-systems",     # ColossalAI
    18: "peft-quantization",    # Intel Neural Compressor
    22: "inference-serving",    # transformers — model runtime as much as library
    23: "inference-serving",    # tokenizers
    26: "peft-quantization",    # PEFT
    27: "training-systems",     # accelerate
    28: "image",                # diffusers
    29: "datasets",             # HF datasets
    30: "benchmark",            # HF evaluate
    31: "agent-sdk",            # smolagents
    64: "cloud-sdk",            # llama-stack
    68: "ai-gateway",           # litellm
    87: "benchmark", 88: "benchmark", 89: "observability",
    90: "observability", 91: "observability",   # evals + tracing platforms
    106: "inference-serving",   # candle
    107: "inference-serving",   # mistral.rs
    113: "training-systems",    # mergekit
    114: "training-systems", 115: "inference-serving",   # torchtune / torchchat
    116: "peft-quantization",   # optimum
    121: "web-framework-python", 122: "web-framework-python",
    123: "web-framework-python", 124: "web-framework-python",
    125: "web-framework-python", 126: "web-framework-python",
    127: "web-framework-python", 128: "web-framework-python",
    136: "graphql-api", 137: "graphql-api",
    138: "orm-migration", 139: "orm-migration", 140: "orm-migration",
    141: "orm-migration",
    142: "http-client", 143: "http-client", 144: "http-client",
    145: "serialization", 146: "config-cli", 147: "config-cli",
    148: "terminal-shell", 149: "terminal-shell",
    150: "observability", 151: "observability",
    152: "resilience", 153: "config-cli", 154: "data-synthesis",
    155: "testing", 156: "code-quality", 157: "code-quality",
    158: "async-runtime", 159: "async-runtime",
    160: "task-queue", 161: "task-queue", 162: "task-queue",
    163: "task-queue", 164: "scheduling",
    165: "web-extract", 166: "web-extract", 167: "web-extract",
    168: "web-extract", 169: "browser-automation", 170: "browser-automation",
    171: "frontend-framework", 172: "frontend-framework",
    173: "frontend-framework", 174: "ui-components", 175: "ui-components",
    176: "frontend-framework", 177: "frontend-framework",
    178: "frontend-framework", 179: "frontend-framework",
    180: "frontend-framework", 181: "frontend-framework",
    182: "frontend-framework", 183: "frontend-framework",
    184: "frontend-framework", 185: "frontend-framework",
    186: "frontend-framework", 187: "frontend-framework",
    188: "frontend-framework", 189: "frontend-framework",
    190: "frontend-framework", 191: "js-build", 192: "js-build",
    193: "js-build", 194: "js-build", 195: "js-build",
    196: "testing", 197: "testing", 198: "testing", 199: "testing",
    200: "ui-components", 201: "data-validation", 202: "api-contract",
    203: "web-framework-misc", 204: "web-framework-misc",
    205: "web-framework-misc", 206: "web-framework-misc",
    207: "web-framework-misc", 208: "web-framework-misc",
    209: "identity-access", 210: "ui-components", 211: "ui-components",
    212: "frontend-framework", 213: "ui-components", 214: "rule-engine",
    215: "web-animation", 216: "css-framework", 217: "ui-components",
    218: "ui-components", 219: "ui-components", 220: "icon-library",
    221: "icon-library", 222: "dataviz", 223: "web-3d", 224: "diagramming",
    225: "diagramming",
    226: "notification", 227: "notification", 228: "notification",
    229: "notification", 230: "workflow-orchestration",
    231: "workflow-orchestration", 232: "workflow-orchestration",
    233: "workflow-orchestration", 234: "workflow-orchestration",
    235: "workflow-orchestration", 236: "workflow-orchestration",
    237: "workflow-orchestration", 238: "workflow-orchestration",
    239: "workflow-orchestration", 240: "workflow-orchestration",
    241: "workflow-orchestration", 242: "workflow-orchestration",
    243: "workflow-orchestration", 244: "workflow-orchestration",
    245: "workflow-orchestration",
    246: "web-framework-go", 247: "web-framework-go", 248: "web-framework-go",
    249: "web-framework-go", 250: "web-framework-go", 251: "web-framework-go",
    252: "web-framework-go", 253: "web-framework-go", 254: "web-framework-go",
    255: "web-framework-go", 256: "config-cli", 257: "config-cli",
    258: "orm-migration", 259: "orm-migration", 260: "web-framework-go",
    261: "web-framework-go", 262: "web-framework-go",
    263: "database", 264: "messaging", 265: "messaging", 266: "messaging",
    267: "rust-ecosystem", 268: "rust-ecosystem", 269: "async-runtime",
    270: "web-framework-rust", 271: "web-framework-rust", 272: "fast-serde",
    273: "database", 274: "orm-migration", 275: "orm-migration",
    276: "frontend-framework", 277: "frontend-framework",
    278: "desktop-app", 279: "observability", 280: "async-runtime",
    281: "web-framework-jvm", 282: "web-framework-jvm",
    283: "web-framework-jvm", 284: "web-framework-jvm",
    285: "web-framework-jvm", 286: "web-framework-jvm",
    287: "web-framework-jvm", 288: "orm-migration", 289: "orm-migration",
    290: "testing", 291: "build-package", 292: "build-package",
    293: "web-framework-jvm", 294: "web-framework-jvm",
    295: "orm-migration",
    296: "web-framework-ruby-php", 297: "build-package",
    298: "web-framework-ruby-php", 299: "web-framework-ruby-php",
    300: "web-framework-ruby-php", 301: "web-framework-ruby-php",
    302: "baas-cms", 303: "baas-cms", 304: "baas-cms",
    305: "baas-cms", 306: "baas-cms",
    307: "kubernetes", 308: "container-build", 309: "container-build",
    310: "container-build", 311: "container-build", 312: "container-build",
    313: "kubernetes", 314: "kubernetes", 315: "kubernetes",
    316: "kubernetes", 317: "kubernetes", 318: "kubernetes",
    319: "kubernetes", 320: "kubernetes", 321: "kubernetes",
    322: "observability", 323: "observability", 324: "observability",
    325: "observability", 326: "observability", 327: "observability",
    328: "observability", 329: "observability", 330: "observability",
    331: "observability", 332: "monitoring", 333: "monitoring",
    334: "dev-toolchain", 335: "kubernetes", 336: "kubernetes",
    337: "iac-terraform", 338: "iac-terraform", 339: "iac-terraform",
    340: "iac-terraform", 341: "ci-provisioning", 342: "ci-provisioning",
    343: "ci-provisioning", 344: "kubernetes", 345: "secrets-crypto",
    346: "secrets-crypto", 347: "identity-access",
    348: "secrets-scan", 349: "secrets-scan",
    350: "database", 351: "database", 352: "database", 353: "database",
    354: "graph-database", 355: "database", 356: "database", 357: "database",
    358: "database", 359: "database", 360: "database", 361: "database",
    362: "data-platform", 363: "dataframe", 364: "data-platform",
    365: "time-series", 366: "time-series", 367: "time-series",
    368: "graph-database", 369: "vector-search", 370: "vector-search",
    371: "vector-search", 372: "vector-search", 373: "vector-search",
    374: "vector-search", 375: "search-engine", 376: "search-engine",
    377: "search-engine", 378: "search-engine",
    379: "messaging", 380: "messaging", 381: "messaging", 382: "messaging",
    383: "messaging", 384: "messaging",
    385: "vpn-tunnel", 386: "vpn-tunnel", 387: "vpn-tunnel",
    388: "vpn-tunnel", 389: "vpn-tunnel", 390: "network-privacy",
    391: "network-privacy", 392: "network-privacy",
    393: "dns-server", 394: "dns-proxy", 395: "dns-proxy",
    396: "dns-server", 397: "dns-server", 398: "messaging",
    399: "identity-access", 400: "identity-access", 401: "identity-access",
    402: "identity-access", 403: "identity-access", 404: "identity-access",
    405: "supply-chain", 406: "secrets-scan", 407: "web-pentest",
    408: "osint", 409: "network-ops", 410: "web-pentest",
    411: "security-ops", 412: "security-ops", 413: "security-ops",
    414: "dfir-forensics", 415: "security-ops", 416: "dfir-forensics",
    417: "web-pentest", 418: "web-pentest",
    419: "fintech", 420: "fintech", 421: "fintech", 422: "fintech",
    423: "fintech", 424: "fintech", 425: "payments-ledger",
    426: "crypto-lib", 427: "trading-infra", 428: "trading-infra",
    429: "trading-infra", 430: "quant-finance", 431: "quant-finance",
    432: "erp-suite", 433: "erp-suite", 434: "erp-suite",
    435: "erp-suite", 436: "erp-suite",
    437: "e-commerce", 438: "e-commerce", 439: "e-commerce",
    440: "e-commerce", 441: "e-commerce", 442: "e-commerce",
    443: "e-commerce", 444: "e-commerce", 445: "e-commerce",
    446: "crm-helpdesk", 447: "crm-helpdesk", 448: "crm-helpdesk",
    449: "crm-helpdesk", 450: "crm-helpdesk", 451: "crm-helpdesk",
    452: "scheduling", 453: "e-commerce", 454: "email-marketing",
    455: "email-marketing", 456: "email-marketing", 457: "accounting",
    458: "accounting", 459: "fintech", 460: "accounting",
    461: "chat-fediverse", 462: "chat-fediverse", 463: "chat-fediverse",
    464: "chat-fediverse", 465: "chat-fediverse", 466: "chat-fediverse",
    467: "telecom-oss", 468: "telecom-oss", 469: "telecom-oss",
    470: "telecom-oss",
    471: "rtc-media", 472: "rtc-media", 473: "rtc-media", 474: "rtc-media",
    475: "rtc-media", 476: "rtc-media", 477: "rtc-media", 478: "rtc-media",
    479: "rtc-media", 480: "rtc-media",
    481: "asr-speech", 482: "asr-speech", 483: "voice-stack",
    484: "voice-stack", 485: "voice-stack", 486: "asr-speech",
    487: "asr-speech", 488: "asr-speech", 489: "asr-speech",
    490: "asr-speech",
    491: "home-automation", 492: "embedded-firmware",
    493: "embedded-firmware", 494: "lora-zigbee", 495: "home-automation",
    496: "iot-home", 497: "iot-home", 498: "embedded-firmware",
    499: "embedded-firmware", 500: "embedded-firmware",
    501: "embedded-firmware", 502: "os-kernel", 503: "embedded-firmware",
    504: "autonomy-stack", 505: "autonomy-stack", 506: "autonomy-stack",
    507: "embedded-firmware", 508: "autonomy-stack",
    509: "robotics-middleware", 510: "robotics-middleware",
    511: "robotics-middleware", 512: "navigation-sim",
    513: "navigation-sim", 514: "physics-engine", 515: "rl-environment",
    516: "rl-library",
    517: "game-engine", 518: "game-engine", 519: "3d-cad",
    520: "3d-reconstruction",
    521: "web-3d", 522: "media-libs", 523: "video-editing",
    524: "self-hosting", 525: "photo-management", 526: "photo-management",
    527: "pdf-tooling", 528: "self-hosting", 529: "self-hosting",
    530: "notes", 531: "notes", 532: "notes", 533: "notes",
    534: "crm-helpdesk", 535: "crm-helpdesk", 536: "crm-helpdesk",
    537: "crm-helpdesk", 538: "crm-helpdesk", 539: "scheduling",
    540: "quality-management", 541: "quality-management",
    542: "crm-helpdesk", 543: "accounting", 544: "accounting",
    545: "accounting",
    546: "clinical-informatics", 547: "clinical-informatics",
    548: "clinical-informatics", 549: "clinical-informatics",
    550: "clinical-informatics", 551: "clinical-informatics",
    552: "clinical-informatics", 553: "clinical-informatics",
    554: "clinical-informatics", 555: "clinical-informatics",
    556: "clinical-informatics",
    557: "lms-platform", 558: "lms-platform", 559: "lms-platform",
    560: "lms-platform", 561: "lms-platform", 562: "learning-science",
    563: "geo-spatial", 564: "geo-spatial", 565: "geo-spatial",
    566: "geo-spatial", 567: "geo-spatial", 568: "map-viz",
    569: "geo-spatial", 570: "geo-spatial", 571: "geo-spatial",
    572: "map-viz", 573: "geo-spatial", 574: "geo-spatial",
    575: "geo-spatial",
    576: "3d-cad", 577: "3d-cad", 578: "3d-cad", 579: "3d-cad",
    580: "3d-cad", 581: "bim-plm", 582: "bim-plm",
    583: "cfd", 584: "cfd", 585: "simulation", 586: "materials-md",
    587: "materials-md", 588: "materials-md", 589: "cheminformatics",
    590: "cheminformatics", 591: "bioinformatics", 592: "single-cell",
    593: "single-cell", 594: "bioinformatics", 595: "bioinformatics",
    596: "single-cell", 597: "bioinformatics", 598: "bioinformatics",
    599: "bioinformatics", 600: "bioinformatics",
    601: "astro-science", 602: "astro-science", 603: "space-flight",
    604: "space-flight", 605: "space-flight", 606: "astro-science",
    607: "astro-science",
    608: "optimization", 609: "optimization", 610: "optimization",
    611: "optimization", 612: "optimization",
    613: "hpc", 614: "mlops-platform", 615: "mlops-platform",
    616: "mlops-platform", 617: "mlops-platform",
    618: "data-validation", 619: "data-platform", 620: "data-platform",
    621: "data-platform",
    622: "bi-analytics", 623: "bi-analytics", 624: "bi-analytics",
    625: "bi-analytics", 626: "dashboard-app", 627: "dashboard-app",
    628: "notebook",
    629: "notebook", 630: "editor-ide", 631: "editor-ide",
    632: "editor-ide", 633: "editor-ide",
    634: "terminal-shell", 635: "terminal-shell", 636: "terminal-shell",
    637: "terminal-shell", 638: "terminal-shell", 639: "terminal-shell",
    640: "terminal-shell", 641: "terminal-shell", 642: "terminal-shell",
    643: "vcs-release", 644: "vcs-release", 645: "vcs-release",
    646: "vcs-release", 647: "docs-tooling", 648: "docs-tooling",
    649: "docs-tooling", 650: "docs-tooling",
}


def load_list() -> List[Dict[str, Any]]:
    rows = []
    if not LIST_FILE.exists():
        return rows
    for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        rows.append({"num": int(parts[0]), "listed": parts[1],
                     "flag": parts[2] if len(parts) > 2 else ""})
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
        return {"num": num, "how": "direct", "slug": chk.get("full_name", ""),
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
                "listed_as": alias.get("listed_as", ""),
                "approximation": bool(alias.get("approximation")),
                "note": alias.get("note", "")}
    return {"num": num, "how": "none", "slug": "",
            "reason": "404 on GitHub and no verified repo behind the label"}


def rows() -> List[Dict[str, Any]]:
    out = []
    for row in load_list():
        res = resolution(row["num"])
        merged = dict(row)
        merged.update({
            "how": res["how"], "slug": res["slug"],
            "license": res.get("license", ""),
            "size_kb": res.get("size_kb", 0),
            "archived": res.get("archived", False),
        })
        if res["how"] == "none":
            merged["reason"] = res["reason"]
        if res.get("approximation"):
            merged["approximation"] = True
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
        "approximated": sum(1 for r in rows() if r.get("approximation")),
        "no_upstream": len(unresolved()),
        "repo_rows": len(rr),
        "unique_slugs": len(unique),
        "in_manifest": len([u for u in unique if u in known]),
        "missing_from_manifest": len([u for u in unique if u not in known]),
        "domains_used": len({domain_for(r["num"]) for r in rr}),
    }


def missing() -> List[Dict[str, Any]]:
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


def tool_user_batch_650j(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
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
           "domain_for", "sections", "status", "missing", "tool_user_batch_650j"]
