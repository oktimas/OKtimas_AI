# -*- coding: utf-8 -*-
"""Classify + curate Hassan's 500d20 list from live GitHub metadata (2026-12-20).

Inputs : brain/data/empire_lesson_500d20_resolution.json (500 verified)
Outputs:
  brain/data/empire_batch_500d20_specs.json   (per-row domain + summary + meta)
  brain/lesson_500d20_specs.py                (curated SPECS for the empire pipeline)
  brain/programme_lesson_500d20.py            (canonical slug slice, all 500)
  brain/data/_w2_domains.txt                  (review table: num|slug|domain|summary)

Every domain must be a key of brain.empire_repos.DOMAIN_OPS (332 domains).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RES = ROOT / "brain" / "data" / "empire_lesson_500d20_resolution.json"
OUT_JSON = ROOT / "brain" / "data" / "empire_batch_500d20_specs.json"
OUT_SPECS = ROOT / "brain" / "lesson_500d20_specs.py"
OUT_PROG = ROOT / "brain" / "programme_lesson_500d20.py"
OUT_TABLE = ROOT / "brain" / "data" / "_w2_domains.txt"
LIST_ID = "500d20"

ACRONYMS = {
    "ai": "AI", "llm": "LLM", "llms": "LLMs", "mcp": "MCP", "cli": "CLI", "sdk": "SDK",
    "api": "API", "ui": "UI", "ux": "UX", "gpt": "GPT", "rag": "RAG", "tui": "TUI",
    "sse": "SSE", "http": "HTTP", "json": "JSON", "yaml": "YAML", "sql": "SQL",
    "pdf": "PDF", "ocr": "OCR", "ts": "TS", "js": "JS", "py": "Py", "os": "OS",
    "vm": "VM", "ci": "CI", "cd": "CD", "ide": "IDE", "tts": "TTS", "asr": "ASR",
    "3d": "3D", "2d": "2D", "db": "DB", "gpu": "GPU", "cpu": "CPU", "aws": "AWS",
    "k8s": "K8s", "a2a": "A2A", "http": "HTTP", "cli": "CLI",
}

PURPOSE = {
    "agent-skills": "agent-skill manifest checks, trigger planning and context budget",
    "catalog-registry": "catalog search, entry lookup and corpus audit",
    "benchmark": "evaluation plans, scoring and benchmark reports",
    "mcp-server": "MCP tool surface, risk review and argument planning",
    "mcp-host": "MCP host config, routing and gateway planning",
    "security-ops": "IOC extraction, engagement planning and finding triage",
    "llm-security": "LLM red-team plans, guardrail checks and attack matrices",
    "sandbox-runtime": "sandbox isolation plans, egress checks and execution budgets",
    "browser-automation": "browser run plans, selector checks and session budgets",
    "computer-use": "computer-use task plans, action checks and screen-vision budgets",
    "web-search": "search plans, result normalisation and citation checks",
    "web-extract": "page text/link extraction and metadata checks",
    "rag-graph": "retrieval routing, ranking and graph extraction",
    "memory": "memory ranking, chunking and temporal recall",
    "multi-agent": "role plans, debate rounds and consensus checks",
    "agent-sdk": "agent spec, tool schema and handoff planning",
    "agent-harness": "context budgets, repo maps and patch plans",
    "agent-workflow": "spec plans, acceptance checks and iteration budgets",
    "agent-architecture": "reasoning plans, scoring and trace compression",
    "workflow-orchestration": "durable execution plans, saga and signal checks",
    "planning": "task plans, status scoring and roadmap checks",
    "prompt-optimization": "prompt scoring, search-space and evolution plans",
    "video": "transcode plans, scene splits and render budgets",
    "video-editing": "edit plans, render budgets and timeline checks",
    "image": "image plans, enhancement and augmentation budgets",
    "audio": "audio features, stem plans and TTS/ASR plans",
    "video": "transcode plans, scene splits and render budgets",
    "rtc-media": "RTC plans, SFU budgets and codec matrices",
    "voice-stack": "voice ASR/TTS plans, wakeword checks and latency budgets",
    "asr-speech": "ASR engine plans, WER budgets and audio checks",
    "talking-head": "talking-head, lip-sync and portrait plans",
    "quant-finance": "portfolio optimisation, risk metrics and backtest stats",
    "finance": "ledger, risk and portfolio planning",
    "e-commerce": "storefront plans, catalog checks and order budgets",
    "marketing-seo": "SERP, robots/sitemap and crawl plans",
    "legaltech": "legal document plans, citation checks and schema design",
    "crm-helpdesk": "CRM plans, pipeline checks and ticket budgets",
    "erp-suite": "module mapping, ledger and stock plans",
    "payments-ledger": "ledger posting plans, double-entry checks and settlement plans",
    "agent-economy": "agent wallet policies, payment rails and spend limits",
    "chain-client": "chain transaction plans, wallet plans and risk checks",
    "database": "database plans, schema checks and capacity budgets",
    "data-platform": "partition, compaction and table-design plans",
    "bi-analytics": "BI plans, metric checks and reporting budgets",
    "data-cli": "query plans, CSV profiling and table transforms",
    "data-synthesis": "synthetic data plans, fidelity and privacy checks",
    "datasets": "dataset cards, labelling plans and agreement checks",
    "learning-corpus": "curriculum maps, study plans and corpus audits",
    "docs-tooling": "docs plans, structure checks and site matrices",
    "api-spec": "OpenAPI lint, codegen plans and mock plans",
    "api-codegen": "spec parsing, codegen plans and breaking-change checks",
    "dev-toolchain": "toolchain, environment matrix and shell/workflow plans",
    "code-quality": "lint, complexity, dead-code and review plans",
    "code-intel": "symbol indexing, AST queries and code search",
    "observability": "check plans, SLO plans and status-page plans",
    "monitoring": "monitor plans, alert checks and budgets",
    "profiling": "profile plans, hotspot reports and roofline checks",
    "ci-provisioning": "CI plans, playbook checks and runner budgets",
    "kubernetes": "K8s plans, manifest checks and cluster budgets",
    "self-hosting": "deploy plans, service catalogs and rollback plans",
    "iac-terraform": "Terraform module plans, review and state budgets",
    "messaging": "topology plans and delivery plans",
    "email-marketing": "campaign plans, list hygiene and deliverability checks",
    "search-engine": "index plans, query matrices and budget checks",
    "notes": "notes plans, markdown checks and budgets",
    "wiki": "wiki plans, markup checks and budgets",
    "desktop-app": "desktop plans, bundle plans and runtime budgets",
    "editor-ide": "editor plans, plugin checks and budgets",
    "terminal-shell": "shell plans, rc checks and budgets",
    "web-framework": "web plans, route checks and budgets",
    "web-framework-python": "ASGI and Python web plans",
    "ui-components": "component adoption plans, API checks and bundle budgets",
    "design-system": "design token plans, component audits and contrast checks",
    "css-framework": "CSS plans, token checks and budgets",
    "web-animation": "animation plans, keyframe checks and budgets",
    "office-docs": "document plans, structure checks and export budgets",
    "3d-cad": "mesh plans, CAD format checks and export plans",
    "geo-spatial": "tile indexes, GeoJSON checks and reprojection plans",
    "iot-home": "home plans, device checks and IoT budgets",
    "robotics-middleware": "ROS graph plans, QoS checks and TF-tree checks",
    "autonomy-stack": "drive/flight scenarios, sensor fusion and geofence checks",
    "rl-environment": "episode stats, comparisons and rollouts",
    "rl-library": "episode stats, GAE and config review",
    "post-training-rl": "config review, training plans and loss checks",
    "model-family": "model cards, config review and quant plans",
    "world-model": "world-model rollouts, MCTS and comparisons",
    "simulation": "ABM specs, queue stats and simulation experiments",
    "computer-use": "computer-use task plans and screen-vision budgets",
    "human": "native planning",
    "general": "planning, validation and estimation over the public contract",
    "secrets-privacy": "vault plans, checks and rotation budgets",
    "carbon-sustainability": "carbon estimates and energy budgets",
    "mobile-framework": "mobile app plans, platform checks and budgets",
    "dashboard-app": "dashboard plans, callback checks and budgets",
    "game-engine": "engine plans, profiles and asset pipelines",
    "monitoring": "monitor plans, alert checks and budgets",
    "container-build": "container image plans, layer audits and repro builds",
    "mlops-platform": "serve plans, rollout checks and budgets",
    "data-cli": "query plans, CSV profiling and table transforms",
    "security-ops": "IOC extraction, engagement planning and finding triage",
    "osint": "footprint plans, username checks and exposure scores",
    "web-pentest": "pentest plans, request checks and budgets",
    "reverse-engineering": "RE session plans, binary checks and budgets",
    "malware-analysis": "malware plans, sample checks and budgets",
    "c2-framework": "C2 OPSEC plans, profile checks and channel budgets",
    "edr-telemetry": "EDR policy plans, telemetry checks and fleet budgets",
    "trading-infra": "FIX plans, checks and latency budgets",
    "game-library": "game scans, metadata matches and backup plans",
    "theme": "theme planning",
    "tui": "TUI planning",
    "data-viz": "visualisation plans, data checks and render budgets",
    "dataviz": "chart specs, data reduction and accessibility checks",
    "knowledge-ontology": "ontology checks, concept relations and schema maps",
    "graph-analytics": "graph stats, centrality and community detection",
    "graph-database": "graph queries, SPARQL plans and schema design",
    "research": "research plans and evidence checks",
    "browser-profile": "browser profile planning",
}

# Explicit per-row domains (verified by hand against the 2026-12-20 metadata dump).
MANUAL = {
    1: "agent-skills", 2: "web-framework-python", 3: "mlops-platform", 4: "agent-skills",
    5: "agent-skills", 6: "messaging", 7: "e-commerce", 8: "mcp-server", 9: "agent-skills",
    10: "agent-skills", 11: "rag-graph", 12: "web-search", 13: "mcp-server", 14: "agent-skills",
    15: "cicd-pipeline", 16: "browser-automation", 17: "workflow-orchestration", 18: "model-family",
    19: "agent-skills", 20: "agent-skills", 21: "agent-workflow", 22: "post-training-rl",
    23: "agent-skills", 24: "quant-finance", 25: "desktop-app", 26: "agent-sdk", 27: "computer-use",
    28: "long-context", 29: "security-ops", 30: "rtc-media", 31: "agent-workflow", 32: "agent-harness",
    33: "video", 34: "agent-harness", 35: "mcp-server", 36: "data-platform", 37: "agent-workflow",
    38: "agent-sdk", 39: "c2-framework", 40: "desktop-app", 41: "rl-environment", 42: "feed-monitor",
    43: "learning-corpus", 44: "bi-analytics", 45: "rl-library", 46: "post-training-rl", 47: "agent-skills",
    48: "agent-sdk", 49: "agent-sdk", 50: "mcp-host", 51: "agent-workflow", 52: "rl-environment",
    53: "bi-analytics", 54: "agent-sdk", 55: "robotics-middleware", 56: "rag-graph", 57: "agent-skills",
    58: "multi-agent", 59: "catalog-registry", 60: "desktop-app", 61: "terminal-shell", 62: "learning-corpus",
    63: "mobile-framework", 64: "agent-sdk", 65: "dev-toolchain", 66: "mcp-server", 67: "agent-skills",
    68: "agent-harness", 69: "agent-harness", 70: "agent-harness", 71: "mcp-server", 72: "agent-sdk",
    73: "agent-sdk", 74: "rl-environment", 75: "agent-skills", 76: "agent-sdk", 77: "llm-security",
    78: "video", 79: "web-search", 80: "catalog-registry", 81: "agent-skills", 82: "ai-gateway",
    83: "observability", 84: "rl-library", 85: "memory", 86: "agent-sdk", 87: "agent-harness",
    88: "mcp-host", 89: "video", 90: "chain-client", 91: "memory", 92: "desktop-automation",
    93: "agent-sdk", 94: "office-docs", 95: "agent-harness", 96: "mcp-server", 97: "catalog-registry",
    98: "planning", 99: "web-animation", 100: "memory", 101: "agent-sdk", 102: "observability",
    103: "catalog-registry", 104: "editor-ide", 105: "editor-ide", 106: "agent-harness", 107: "agent-sdk",
    108: "sandbox-runtime", 109: "benchmark", 110: "web-framework", 111: "agent-sdk", 112: "self-improvement",
    113: "self-hosting", 114: "code-quality", 115: "sandbox-runtime", 116: "llm-security", 117: "graph-analytics",
    118: "simulation", 119: "agent-sdk", 120: "planning", 121: "reverse-engineering", 122: "editor-ide",
    123: "mcp-server", 124: "general", 125: "talking-head", 126: "mcp-server", 127: "video", 128: "agent-skills",
    129: "rtc-media", 130: "rag-graph", 131: "rl-library", 132: "agent-sdk", 133: "agent-skills", 134: "search-engine",
    135: "agent-sdk", 136: "agent-harness", 137: "sandbox-runtime", 138: "rag-graph", 139: "voice-stack",
    140: "world-model", 141: "security-ops", 142: "computer-use", 143: "agent-skills", 144: "payments-ledger",
    145: "api-spec", 146: "quant-finance", 147: "datasets", 148: "browser-automation", 149: "multi-agent",
    150: "learning-corpus", 151: "browser-automation", 152: "rag-graph", 153: "desktop-app", 154: "catalog-registry",
    155: "malware-analysis", 156: "agent-skills", 157: "browser-automation", 158: "code-intel", 159: "database-cli",
    160: "image", 161: "agent-harness", 162: "agent-sdk", 163: "mcp-server", 164: "agent-workflow", 165: "agent-skills",
    166: "agent-harness", 167: "agent-sdk", 168: "quant-finance", 169: "catalog-registry", 170: "agent-harness",
    171: "training-systems", 172: "search-engine", 173: "agent-harness", 174: "wiki", 175: "osint",
    176: "agent-sdk", 177: "agent-skills", 178: "workflow-orchestration", 179: "multi-agent", 180: "mcp-server",
    181: "agent-skills", 182: "self-hosting", 183: "model-family", 184: "geo-spatial", 185: "editor-ide",
    186: "agent-skills", 187: "agent-skills", 188: "multi-agent", 189: "desktop-app", 190: "document-ai",
    191: "bi-analytics", 192: "llm-security", 193: "database", 194: "agent-skills", 195: "agent-sdk",
    196: "agent-skills", 197: "catalog-registry", 198: "dev-toolchain", 199: "video", 200: "agent-skills",
    201: "learning-corpus", 202: "agent-skills", 203: "quant-finance", 204: "agent-sdk", 205: "mcp-server",
    206: "catalog-registry", 207: "mcp-server", 208: "dev-toolchain", 209: "mcp-host", 210: "quant-finance",
    211: "video", 212: "kubernetes", 213: "memory", 214: "agent-sdk", 215: "dashboard-app", 216: "catalog-registry",
    217: "catalog-registry", 218: "agent-sdk", 219: "quant-finance", 220: "erp-suite", 221: "agent-harness",
    222: "catalog-registry", 223: "memory", 224: "agent-sdk", 225: "carbon-sustainability", 226: "mcp-server",
    227: "dashboard-app", 228: "quant-finance", 229: "agent-sdk", 230: "dev-toolchain", 231: "3d-cad",
    232: "rl-library", 233: "monitoring", 234: "data-platform", 235: "agent-sdk", 236: "agent-sdk",
    237: "mcp-server", 238: "e-commerce", 239: "browser-automation", 240: "e-commerce", 241: "agent-skills",
    242: "web-pentest", 243: "agent-harness", 244: "agent-skills", 245: "voice-stack", 246: "video-editing",
    247: "agent-skills", 248: "iot-home", 249: "agent-harness", 250: "agent-skills", 251: "multi-agent",
    252: "computer-use", 253: "data-cli", 254: "crm-helpdesk", 255: "mcp-server", 256: "agent-sdk",
    257: "benchmark", 258: "mcp-server", 259: "multi-agent", 260: "multi-agent", 261: "llm-security",
    262: "rag-graph", 263: "code-intel", 264: "learning-corpus", 265: "self-hosting", 266: "agent-skills",
    267: "css-framework", 268: "desktop-app", 269: "prompt-optimization", 270: "multi-agent", 271: "agent-harness",
    272: "kubernetes", 273: "web-extract", 274: "agent-skills", 275: "benchmark", 276: "computer-use",
    277: "agent-sdk", 278: "sandbox-runtime", 279: "browser-automation", 280: "web-search", 281: "computer-use",
    282: "dev-toolchain", 283: "agent-sdk", 284: "secrets-privacy", 285: "catalog-registry", 286: "computer-use",
    287: "agent-skills", 288: "notes", 289: "memory", 290: "profiling", 291: "video", 292: "sandbox-runtime",
    293: "agent-skills", 294: "catalog-registry", 295: "image", 296: "computer-use", 297: "autonomy-stack",
    298: "browser-automation", 299: "llm-security", 300: "self-improvement", 301: "rl-environment", 302: "ai-gateway",
    303: "catalog-registry", 304: "post-training-rl", 305: "agent-sdk", 306: "computer-use", 307: "learning-corpus",
    308: "mcp-server", 309: "agent-skills", 310: "inference-serving", 311: "ci-provisioning", 312: "agent-harness",
    313: "api-spec", 314: "catalog-registry", 315: "agent-skills", 316: "reverse-engineering", 317: "learning-corpus",
    318: "security-ops", 319: "marketing-seo", 320: "design-system", 321: "catalog-registry", 322: "agent-harness",
    323: "multi-agent", 324: "browser-automation", 325: "web-search", 326: "agent-sdk", 327: "legaltech",
    328: "web-pentest", 329: "osint", 330: "notes", 331: "memory", 332: "agent-sdk", 333: "multi-agent",
    334: "agent-architecture", 335: "editor-ide", 336: "web-pentest", 337: "editor-ide", 338: "mcp-server",
    339: "agent-sdk", 340: "browser-automation", 341: "mcp-server", 342: "agent-skills", 343: "agent-skills",
    344: "agent-sdk", 345: "agent-skills", 346: "ui-components", 347: "agent-sdk", 348: "learning-corpus",
    349: "agent-sdk", 350: "dns-proxy", 351: "memory", 352: "desktop-app", 353: "video-editing", 354: "agent-harness",
    355: "web-extract", 356: "agent-sdk", 357: "desktop-app", 358: "learning-corpus", 359: "api-codegen",
    360: "catalog-registry", 361: "kubernetes", 362: "agent-sdk", 363: "3d-cad", 364: "observability",
    365: "docs-tooling", 366: "video", 367: "agent-skills", 368: "sandbox-runtime", 369: "agent-sdk",
    370: "cloud-storage", 371: "messaging", 372: "agent-sdk", 373: "agent-sdk", 374: "code-quality",
    375: "e-commerce", 376: "multi-agent", 377: "prompt-optimization", 378: "learning-corpus", 379: "agent-harness",
    380: "agent-sdk", 381: "model-family", 382: "email-marketing", 383: "rag-graph", 384: "editor-ide",
    385: "agent-skills", 386: "agent-harness", 387: "mobile-framework", 388: "agent-sdk", 389: "monitoring",
    390: "mcp-host", 391: "multi-agent", 392: "catalog-registry", 393: "mcp-server", 394: "post-training-rl",
    395: "catalog-registry", 396: "mcp-server", 397: "benchmark", 398: "agent-skills", 399: "model-family",
    400: "docs-tooling", 401: "self-improvement", 402: "agent-economy", 403: "memory", 404: "agent-skills",
    405: "agent-sdk", 406: "agent-skills", 407: "rl-environment", 408: "sandbox-runtime", 409: "computer-use",
    410: "computer-use", 411: "analytics", 412: "learning-corpus", 413: "rag-graph", 414: "data-cli",
    415: "code-intel", 416: "mcp-host", 417: "agent-harness", 418: "post-training-rl", 419: "agent-skills",
    420: "agent-skills", 421: "agent-harness", 422: "agent-sdk", 423: "rl-environment", 424: "learning-corpus",
    425: "agent-sdk", 426: "erp-suite", 427: "knowledge-ontology", 428: "agent-workflow", 429: "agent-skills",
    430: "multi-agent", 431: "agent-harness", 432: "agent-skills", 433: "mcp-host", 434: "dev-toolchain",
    435: "data-synthesis", 436: "browser-automation", 437: "agent-harness", 438: "agent-harness", 439: "database",
    440: "agent-skills", 441: "agent-architecture", 442: "agent-skills", 443: "rl-environment", 444: "messaging",
    445: "self-improvement", 446: "benchmark", 447: "web-search", 448: "learning-corpus", 449: "catalog-registry",
    450: "data-platform", 451: "catalog-registry", 452: "agent-skills", 453: "asr-speech", 454: "agent-sdk",
    455: "catalog-registry", 456: "audio", 457: "agent-skills", 458: "mcp-server", 459: "catalog-registry",
    460: "workflow-orchestration", 461: "learning-corpus", 462: "agent-skills", 463: "terminal-shell", 464: "multi-agent",
    465: "agent-skills", 466: "catalog-registry", 467: "agent-workflow", 468: "catalog-registry", 469: "memory",
    470: "dataviz", 471: "mcp-server", 472: "compute-accel", 473: "computer-use", 474: "browser-automation",
    475: "post-training-rl", 476: "agent-harness", 477: "agent-sdk", 478: "agent-workflow", 479: "self-hosting",
    480: "agent-architecture", 481: "dev-toolchain", 482: "code-quality", 483: "multi-agent", 484: "agent-skills",
    485: "agent-skills", 486: "feed-monitor", 487: "video", 488: "agent-skills", 489: "agent-sdk",
    490: "agent-skills", 491: "workflow-orchestration", 492: "agent-skills", 493: "data-platform", 494: "agent-sdk",
    495: "iac-terraform", 496: "agent-skills", 497: "robotics-middleware", 498: "messaging", 499: "agent-skills",
    500: "mcp-host",
}


def _display(name: str) -> str:
    parts = re.split(r"[-_.\s]+", name or "")
    out = []
    for p in parts:
        if not p:
            continue
        low = p.lower()
        if low in ACRONYMS:
            out.append(ACRONYMS[low])
        elif p.isupper() and len(p) <= 5:
            out.append(p)
        else:
            out.append(p[0].upper() + p[1:])
    return " ".join(out) or name or "Repo"


def _clean_desc(desc: str) -> str:
    s = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]", " ", desc or "")
    s = re.sub(r"\s+", " ", s).strip(" -–—|🔮🤖🔌🧩⚙️🚀✨")
    return s


def _summary(num: int, slug: str, name: str, desc: str, domain: str) -> str:
    owner = slug.split("/", 1)[0]
    disp = _display(name)
    clean = _clean_desc(desc)
    purpose = PURPOSE.get(domain) or PURPOSE["general"]
    if len(clean) >= 28 and len(clean.split()) >= 5:
        cut = clean[:190].rstrip()
        if len(clean) > 190:
            cut = cut.rsplit(" ", 1)[0] + "…"
        s = "%s — %s." % (cut, purpose)
    else:
        s = "%s (%s) — %s." % (disp, owner, purpose)
    if len(s) < 24 or len(s.split()) < 4:
        s = "%s (%s) — %s." % (disp, owner, purpose)
    return s


def main() -> int:
    from brain import empire_repos as er
    valid = set(er.DOMAIN_OPS)
    rows = json.loads(RES.read_text(encoding="utf-8"))
    assert len(rows) == 500, len(rows)
    specs = []
    domains: dict[str, int] = {}
    table = []
    for r in rows:
        num = int(r["num"])
        slug = r["resolved"]
        meta = r.get("meta") or {}
        name = slug.split("/", 1)[1]
        desc = meta.get("description") or ""
        topics = [str(t).lower() for t in (meta.get("topics") or [])]
        domain = MANUAL.get(num) or "general"
        if domain not in valid:
            raise SystemExit("invalid domain %r for %d" % (domain, num))
        summary = _summary(num, slug, name, desc, domain)
        domains[domain] = domains.get(domain, 0) + 1
        spec = {
            "num": num, "slug": slug, "name": _display(name), "repo_name": name,
            "domain": domain, "summary": summary,
            "description": _clean_desc(desc), "topics": topics,
            "stars": meta.get("stars") or 0, "language": meta.get("language") or "",
            "size_kb": meta.get("size_kb") or 0, "archived": bool(meta.get("archived")),
            "default_branch": meta.get("default_branch") or "",
            "pushed_at": meta.get("pushed_at") or "", "homepage": meta.get("homepage") or "",
            "url": "https://github.com/" + slug,
            "license": r.get("license", "unverified"),
            "license_verified": bool(r.get("verified")),
            "license_detail": r.get("detail", ""),
            "link_status": r.get("link_status", "ok"),
            "list_id": LIST_ID,
        }
        specs.append(spec)
        table.append("%3d|%-52s|%-24s|%s" % (num, slug, domain, summary[:110]))

    OUT_JSON.write_text(json.dumps(specs, indent=1, ensure_ascii=False), encoding="utf-8")
    OUT_TABLE.write_text("\n".join(table) + "\n", encoding="utf-8")

    # lesson_500d20_specs.py
    lines = [
        '"""Curated specs for Hassan\'s list #500d20 (500 rows, verified 2026-12-20) — generated.',
        "",
        "Source: `brain/data/empire_user_list_500d20.txt` + live GitHub metadata",
        "(`empire_lesson_500d20_resolution.json`).  SPECS[num] = (domain, summary).",
        "Regenerate: `python scripts/w2_classify_500d20.py`.",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "500d20"',
        "COUNT = %d" % len(specs),
        "",
        "SPECS = {",
    ]
    for s in specs:
        lines.append("    %d: (%r, %r)," % (s["num"], s["domain"], s["summary"]))
    lines += [
        "}",
        "",
        "EXTRA_OPS = {}",
        "",
        "",
        "def covered_user_numbers() -> list:",
        "    return sorted(SPECS)",
        "",
        "",
        "def status() -> dict:",
        "    from brain import user_batch_500d20 as ub",
        "",
        "    repo = ub.repo_rows()",
        "    nums = [r[\"num\"] for r in repo]",
        "    slugs = [r[\"slug_lower\"] for r in repo]",
        "    dups = sorted({s for s in slugs if slugs.count(s) > 1})",
        "    return {",
        "        \"list\": LIST_ID,",
        "        \"expected\": len(repo),",
        "        \"curated\": len(SPECS),",
        "        \"missing_numbers\": [n for n in nums if n not in SPECS],",
        "        \"out_of_range\": [n for n in SPECS if n not in nums],",
        "        \"duplicate_slugs\": len(dups),",
        "        \"domains\": len({d for d, _ in SPECS.values()}),",
        "    }",
        "",
        "",
        "__all__ = [\"SPECS\", \"EXTRA_OPS\", \"COUNT\", \"LIST_ID\",",
        "           \"covered_user_numbers\", \"status\"]",
        "",
    ]
    OUT_SPECS.write_text("\n".join(lines), encoding="utf-8")

    # programme_lesson_500d20.py — all unique resolved slugs in list order
    slugs, seen = [], set()
    for s in specs:
        key = s["slug"].lower()
        if key not in seen:
            seen.add(key)
            slugs.append(s["slug"])
    digest = hashlib.sha256("\n".join(x.lower() for x in slugs).encode("utf-8")).hexdigest()
    plines = [
        '"""User list #500d20 (Hassan, 2026-12-19) — 500 verified repos, generated.',
        "",
        "Source: `brain/data/empire_user_list_500d20.txt` (exact order, never renumbered).",
        "Regenerate with `python scripts/w2_classify_500d20.py`.",
        "",
        "Slugs: %d" % len(slugs),
        "SHA-256 of the joined list: %s" % digest,
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "500d20"',
        "COUNT = %d" % len(slugs),
        'SHA256 = "%s"' % digest,
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    plines += ["    %r," % s for s in slugs]
    plines += [")", "", "__all__ = [\"LESSON_SLUGS\", \"COUNT\", \"SHA256\", \"LIST_ID\"]", ""]
    OUT_PROG.write_text("\n".join(plines), encoding="utf-8")

    print("specs:", len(specs), "| domains:", len(domains))
    print(json.dumps(dict(sorted(domains.items(), key=lambda kv: -kv[1])), ensure_ascii=False, indent=0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
