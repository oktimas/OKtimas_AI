"""Hassan's repo list 650n (#1-#500, 2026-12-19) — AI agents, skills, MCP servers,
frameworks, CLIs, benchmarks and awesome-* indexes.

Exact, never renumbered.  Source of truth:

    brain/data/empire_user_list_650n.txt        num|owner/repo[|flag]
    brain/data/empire_user_list_650n_raw.txt    the pasted URLs, untouched

Facts this module refuses to hide:

1. The list arrived as 500 plain GitHub URLs.  `scripts/lesson_650n_pipeline.py`
   asked api.github.com about every slug: 497 exist as written, 2 moved (GitHub
   redirect), 1 (`michaelshimeles/ralphy`) is 404 and was left UNRESOLVED with
   the reason — the label `ralphy` matches several unrelated forks, so nothing
   was invented to make the number look better.
2. 36 rows already belonged to earlier batches; they were NOT re-integrated.
   Only the new repos were seeded (`list_id: 650n`).

Public API:
    rows() / repo_rows() / unresolved() / by_num() / by_slug()
    resolution(num) / domain_for(num) / sections() / status() / missing()
    tool_user_batch_650n()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650n.txt"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650n_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650n_aliases.json"
MANUAL_FILE = ROOT / "brain" / "data" / "empire_batch_650n_manual.json"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

EXPECTED_COUNT = 500
LIST_ID = "650n"

# default domain per block of 10 rows (the paste is loosely thematic); every
# row whose real topic differs has an explicit override below.
SECTION_RANGES = (
    (1, 10, "agent-sdk"), (11, 20, "agent-harness"), (21, 30, "agent-skills"),
    (31, 40, "agent-harness"), (41, 50, "agent-sdk"), (51, 60, "agent-sdk"),
    (61, 70, "agent-skills"), (71, 80, "agent-skills"), (81, 90, "agent-skills"),
    (91, 100, "agent-skills"), (101, 110, "agent-skills"), (111, 120, "agent-sdk"),
    (121, 130, "agent-sdk"), (131, 140, "agent-sdk"), (141, 150, "agent-sdk"),
    (151, 160, "agent-sdk"), (161, 170, "agent-sdk"), (171, 180, "agent-sdk"),
    (181, 190, "agent-sdk"), (191, 200, "agent-sdk"), (201, 210, "agent-sdk"),
    (211, 220, "agent-sdk"), (221, 230, "agent-sdk"), (231, 240, "agent-skills"),
    (241, 250, "agent-skills"), (251, 260, "agent-sdk"), (261, 270, "agent-skills"),
    (271, 280, "agent-skills"), (281, 290, "agent-skills"), (291, 300, "agent-sdk"),
    (301, 310, "agent-sdk"), (311, 320, "agent-sdk"), (321, 330, "agent-sdk"),
    (331, 340, "agent-sdk"), (341, 350, "agent-sdk"), (351, 360, "agent-sdk"),
    (361, 370, "agent-sdk"), (371, 380, "agent-sdk"), (381, 390, "agent-sdk"),
    (391, 400, "agent-skills"), (401, 410, "agent-sdk"), (411, 420, "agent-sdk"),
    (421, 430, "agent-sdk"), (431, 440, "agent-sdk"), (441, 450, "agent-sdk"),
    (451, 460, "agent-sdk"), (461, 470, "agent-sdk"), (471, 480, "agent-skills"),
    (481, 490, "agent-skills"), (491, 500, "agent-sdk"),
)

# rows whose real topic differs from their block default
DOMAIN_OVERRIDE = {
    1: "learning-corpus", 2: "multi-agent", 3: "analytics", 4: "rl-environment",
    5: "test-automation", 6: "rag-graph", 7: "sandbox-runtime", 8: "mcp-server",
    9: "web-pentest", 10: "inference-serving",
    12: "agent-skills", 13: "asr-speech", 14: "memory", 16: "learning-corpus",
    17: "agent-sdk", 18: "container-build", 19: "workflow-orchestration", 20: "multi-agent",
    22: "mcp-server", 24: "graph-database", 25: "agent-harness", 27: "video-editing",
    29: "agent-harness", 30: "blockchain-defi",
    32: "messaging", 33: "reasoning", 34: "computer-use", 37: "agent-workflow",
    38: "self-improvement", 40: "agent-sdk",
    41: "test-automation", 42: "learning-corpus", 44: "mobile-framework",
    45: "terminal-shell", 47: "browser-automation", 48: "agent-skills", 50: "general",
    51: "frontend-framework", 52: "learning-corpus", 53: "talking-head",
    55: "dev-toolchain", 56: "general", 57: "code-quality", 58: "learning-corpus",
    59: "code-intel", 60: "multi-agent",
    62: "voice-stack", 63: "agent-harness", 64: "mcp-host", 65: "web-pentest",
    66: "planning", 67: "code-intel", 68: "benchmark", 69: "mobile-framework",
    70: "jvm-ecosystem",
    72: "code-quality", 73: "security-ops", 74: "desktop-app", 75: "bioinformatics",
    76: "video", 77: "learning-corpus", 78: "web-browser", 79: "agent-sdk", 80: "multi-agent",
    82: "mcp-server", 83: "editor-ide", 84: "mcp-server", 85: "audio", 86: "agent-sdk",
    87: "desktop-automation", 89: "chain-node", 90: "dev-toolchain",
    92: "sandbox-runtime", 93: "computer-use", 95: "prompt-optimization",
    96: "self-hosting", 97: "quant-finance", 98: "mobile-framework",
    99: "learning-corpus", 100: "quant-finance",
    101: "mcp-server", 103: "agent-workflow", 104: "security-ops", 106: "diagramming",
    108: "docs-tooling", 109: "database",
    111: "storage-virtualization", 112: "data-platform", 113: "multi-agent",
    114: "computer-use", 115: "agent-sdk", 117: "multi-agent", 118: "agent-harness",
    119: "desktop-app", 120: "mcp-server",
    121: "knowledge-ontology", 123: "vision-toolkit", 124: "multi-agent",
    125: "agent-workflow", 126: "memory", 128: "rl-environment",
    129: "learning-corpus", 130: "document-ai",
    131: "web-animation", 133: "image", 134: "translation-speech", 135: "docs-tooling",
    136: "quant-finance", 137: "computer-use", 138: "agent-skills", 139: "multi-agent",
    140: "vision-toolkit",
    141: "browser-automation", 143: "observability", 144: "learning-corpus",
    145: "trading-infra", 146: "learning-corpus", 147: "agent-sdk", 148: "benchmark",
    149: "agent-skills", 150: "data-platform",
    151: "mcp-server", 152: "notes", 153: "dev-toolchain", 154: "web-extract",
    155: "rag-graph", 156: "mcp-server", 157: "agent-sdk", 158: "agent-skills",
    159: "learning-corpus", 160: "terminal-shell",
    161: "benchmark", 162: "notes", 163: "memory", 164: "mcp-server",
    165: "learning-corpus", 166: "learning-corpus", 167: "agent-sdk", 168: "image",
    169: "agent-sdk", 170: "general",
    171: "learning-corpus", 172: "asr-speech", 173: "agent-harness", 174: "video-editing",
    175: "social-capture", 176: "memory", 177: "office-docs", 178: "vision-toolkit",
    179: "desktop-app", 180: "web-framework",
    181: "vector-search", 182: "dev-toolchain", 183: "general", 184: "learning-corpus",
    186: "image", 187: "rl-library", 188: "video-editing", 189: "notebook", 190: "rl-library",
    191: "general", 192: "bi-analytics", 193: "agent-harness", 194: "agent-skills",
    195: "observability", 196: "docs-tooling", 197: "code-intel", 199: "mcp-server",
    200: "mcp-server",
    202: "multi-agent", 204: "agent-sdk", 205: "general", 206: "agent-skills",
    207: "mcp-server", 208: "agent-skills", 210: "multi-agent",
    212: "video", 213: "robotics-middleware", 214: "browser-automation",
    215: "desktop-app", 216: "general", 217: "learning-corpus", 218: "formal-methods",
    219: "agent-workflow", 220: "agent-skills",
    221: "video", 222: "agent-workflow", 223: "code-intel", 224: "secrets-crypto",
    226: "agent-harness", 227: "learning-corpus", 229: "rl-library", 230: "quant-finance",
    232: "learning-corpus", 234: "mcp-server", 235: "mcp-host", 236: "learning-corpus",
    237: "erp-suite", 238: "web-extract", 239: "inference-serving",
    241: "learning-corpus", 242: "learning-corpus", 243: "multi-agent", 245: "office-docs",
    246: "web-browser", 247: "network-ops", 248: "learning-corpus",
    249: "frontend-framework", 250: "agent-sdk",
    251: "benchmark", 252: "mcp-host", 253: "security-ops", 254: "general",
    255: "computer-use", 256: "agent-sdk", 257: "email-server", 258: "messaging",
    259: "talking-head", 260: "malware-analysis",
    261: "memory", 263: "crm-helpdesk", 264: "document-ai", 265: "web-extract",
    267: "data-platform", 268: "learning-corpus", 269: "agent-sdk", 270: "security-ops",
    272: "desktop-app", 273: "database", 274: "web-browser", 275: "voice-stack",
    276: "general", 277: "agent-workflow", 279: "mcp-server", 280: "learning-corpus",
    281: "security-ops", 282: "memory", 283: "agent-harness", 284: "social-capture",
    285: "desktop-app", 286: "web-framework-python", 287: "general", 288: "agent-skills",
    289: "multi-agent", 290: "sandbox-runtime",
    291: "database", 292: "design-system", 293: "quant-finance", 294: "agent-harness",
    295: "agent-sdk", 296: "general", 297: "mcp-server", 298: "agent-harness",
    299: "general", 300: "mcp-host",
    302: "agent-skills", 303: "code-intel", 304: "general", 305: "scholarly-publishing",
    306: "terminal-shell", 307: "code-intel", 308: "video", 309: "memory", 310: "general",
    311: "agent-skills", 312: "jvm-ecosystem", 313: "agent-sdk", 315: "dev-toolchain",
    316: "talking-head", 317: "vision-models", 318: "agent-skills", 319: "agent-sdk",
    320: "agent-harness",
    321: "learning-corpus", 322: "vision-toolkit", 323: "video-editing",
    324: "agent-harness", 325: "agent-workflow", 326: "computer-use",
    327: "editor-ide", 328: "agent-sdk", 329: "agent-skills", 330: "agent-skills",
    331: "agent-sdk", 332: "memory", 333: "multi-agent", 334: "agent-sdk",
    335: "ml-framework", 336: "scholarly-publishing", 337: "security-ops",
    338: "long-context", 340: "graph-database",
    341: "secrets-privacy", 342: "mcp-server", 343: "agent-sdk", 344: "general",
    345: "notes", 346: "agent-harness", 347: "editor-ide", 348: "general",
    349: "general", 350: "agent-harness",
    351: "security-ops", 352: "learning-corpus", 353: "benchmark",
    354: "learning-corpus", 355: "general", 356: "long-context",
    357: "learning-corpus", 358: "self-improvement", 359: "video-editing",
    360: "computer-use",
    361: "workflow-orchestration", 362: "terminal-shell", 363: "general",
    364: "scaffolding", 365: "agent-harness", 366: "browser-automation",
    367: "audio", 368: "model-family", 369: "multi-agent", 370: "observability",
    371: "agent-sdk", 372: "agent-sdk", 373: "general", 374: "agent-skills",
    375: "docs-tooling", 376: "benchmark", 377: "learning-corpus",
    378: "math-symbolic", 379: "database", 380: "learning-corpus",
    381: "voice-stack", 382: "translation-speech", 383: "learning-corpus",
    384: "prompt-optimization", 385: "learning-corpus", 386: "workflow-orchestration",
    387: "general", 388: "mcp-server", 389: "general", 390: "agent-sdk",
    391: "voice-stack", 392: "web-pentest", 393: "multi-agent", 394: "multi-agent",
    395: "sandbox-runtime", 396: "agent-skills", 397: "video-editing",
    398: "agent-skills", 399: "learning-corpus", 400: "cicd-pipeline",
    401: "document-ai", 402: "legaltech", 403: "general", 404: "security-ops",
    405: "memory", 406: "desktop-app", 407: "learning-corpus",
    408: "web-framework-ruby-php", 410: "general",
    411: "agent-workflow", 412: "3d-cad", 415: "vision-toolkit",
    416: "ui-components", 417: "ui-visual", 418: "learning-corpus",
    419: "notes", 420: "desktop-app",
    421: "agent-harness", 422: "agent-workflow", 423: "general",
    426: "ui-components", 427: "browser-automation", 428: "learning-corpus",
    429: "mcp-host", 430: "code-intel",
    431: "desktop-app", 432: "multi-agent", 433: "agent-harness",
    434: "rl-library", 435: "general", 436: "learning-corpus",
    437: "quant-finance", 438: "agent-skills", 439: "game-engine", 440: "synthetic-data",
    441: "general", 442: "agent-workflow", 443: "learning-corpus",
    444: "rl-environment", 445: "embedded-firmware", 446: "mcp-host",
    447: "agent-skills", 449: "terminal-shell", 450: "multi-agent",
    451: "agent-skills", 453: "computer-use", 454: "office-docs",
    455: "synthetic-data", 457: "multi-agent", 459: "agent-skills",
    460: "video-editing",
    461: "document-ai", 462: "general", 464: "computer-use", 465: "computer-use",
    468: "general", 469: "security-ops", 470: "agent-skills",
    471: "learning-corpus", 472: "agent-skills", 473: "self-hosting",
    474: "web-extract", 475: "general", 476: "dev-toolchain", 477: "mcp-server",
    478: "quant-finance", 479: "agent-harness", 480: "dev-toolchain",
    481: "agent-harness", 482: "agent-skills", 483: "workflow-orchestration",
    485: "memory", 486: "mcp-host", 487: "general", 488: "mobile-framework",
    489: "agent-harness", 490: "mcp-host",
    491: "frontend-framework", 493: "terminal-shell", 494: "agent-harness",
    495: "learning-corpus", 496: "rag-graph", 498: "talking-head",
    499: "learning-corpus", 500: "multi-agent",
}


def load_list(path: Path | None = None) -> List[Dict[str, Any]]:
    """Parse the list file into rows (num, listed, flag). Never renumbers."""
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
        _ALIASES = _load_json(ALIAS_FILE, "rows")
    return _ALIASES


def _manual() -> dict:
    global _MANUAL
    if _MANUAL is None:
        _MANUAL = _load_json(MANUAL_FILE, "rows")
    return _MANUAL


def _manual_resolution(num: str, listed: str) -> Dict[str, Any]:
    man = _manual().get(num) or {}
    if man:
        if not man.get("slug"):
            return {"how": "none", "reason": man.get("reason") or "no verified repo",
                    "slug": ""}
        return {"num": int(num), "how": "alias", "slug": man["slug"],
                "license": man.get("license", "NOASSERTION"),
                "size_kb": int(man.get("size_kb") or 0),
                "archived": bool(man.get("archived", False)),
                "default_branch": man.get("default_branch", "main"),
                "listed_as": man.get("listed_as") or listed,
                "evidence": man.get("evidence", "manual")}
    return {"how": "none", "reason": "404 on GitHub and no verified repo behind the row",
            "slug": ""}


def resolution(num: int) -> Dict[str, Any]:
    """How one row resolves: direct | alias | none, plus upstream metadata."""
    chk = _checks().get(str(num)) or {}
    if chk.get("status") == "ok":
        return {"num": num, "how": "direct", "slug": chk["full_name"],
                "license": chk.get("license", "NOASSERTION"),
                "size_kb": chk.get("size_kb", 0),
                "archived": chk.get("archived", False),
                "default_branch": chk.get("default_branch", "main")}
    listed = ""
    for row in load_list():
        if row["num"] == num:
            listed = row["listed"]
            break
    man = _manual().get(str(num))
    if man is not None:
        return _manual_resolution(str(num), listed)
    alias = _aliases().get(str(num)) or {}
    if alias.get("how") in ("renamed", "prior") and alias.get("slug"):
        return {"num": num, "how": "alias", "slug": alias["slug"],
                "license": "NOASSERTION", "size_kb": 0, "archived": False,
                "default_branch": "main", "listed_as": alias.get("listed", listed),
                "evidence": alias.get("evidence", "renamed")}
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


def tool_user_batch_650n(action: str = "status", **kwargs: Any) -> Dict[str, Any]:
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
           "domain_for", "sections", "status", "missing", "tool_user_batch_650n"]
