# -*- coding: utf-8 -*-
"""Generate `brain/lesson_1000_specs.py` — curated domain + summary per row.

Curation is deterministic and auditable:
  * the domain comes from `brain.user_batch_1000.DOMAIN_MAP` (hand-curated) and
    is validated against `brain.empire_repos.DOMAIN_OPS` — an unknown domain
    aborts the build instead of silently degrading to "general";
  * the summary states only what that domain's *real* op list delivers, so the
    description can never promise a capability the engine does not have.

    python scripts/gen_lesson_1000_specs.py --check
    python scripts/gen_lesson_1000_specs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_1000 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_1000_specs.py"

# domain -> what the native ops actually deliver (mirrors DOMAIN_OPS entries)
DOMAIN_PURPOSE = {
    "accounting": "ledger balancing, invoice plans, billing meters and reconciliation checks",
    "adversarial-ml": "attack plans, robustness checks and model-scan planning",
    "agent-economy": "agent wallet policy, on-chain plans, payment rails and spend limits",
    "agent-harness": "context-budget plans, patch plans, repo maps and agent cost plans",
    "agent-sdk": "agent specs, tool schemas, handoff plans and cost plans",
    "agent-workflow": "spec plans, acceptance checks, iteration plans and cost plans",
    "ai-gateway": "model routing, fallback plans, cost estimates and gateway rate plans",
    "analytics": "event plans, funnel analysis and attribution plans",
    "api-spec": "spec linting, codegen plans, doc-site plans and mock generation",
    "asr-speech": "ASR engine plans, WER budgets and audio precondition checks",
    "benchmark": "deterministic grading, reports, needle probes and answer normalisation",
    "browser-automation": "automation plans, stealth checks and session budgets",
    "catalog-registry": "catalogue search, entry shaping and catalogue audits",
    "causal-inference": "DAG checks, adjustment sets, effect estimates, refutation and instruments",
    "chat-fediverse": "federation plans, protocol checks and federation budgets",
    "cloud-security": "CSPM plans, policy checks and cloud-security budgets",
    "cloud-storage": "object-store plans, bucket checks and object budgets",
    "code-intel": "symbol indexes, reference lookup, AST queries, rewrite plans and LSP surfaces",
    "code-quality": "lint/format plans, complexity and dead-code reports, SAST and taint plans",
    "compliance-audit": "control maps, audit plans and OSCAL checks",
    "container-build": "image plans, layer audits, reproducible-build plans and size budgets",
    "crm-helpdesk": "CRM plans, pipeline checks and ticket budgets",
    "dashboard-app": "dashboard plans, callback checks and dashboard budgets",
    "data-platform": "partition plans, compaction plans, table design and query-cost estimates",
    "data-validation": "schema checks, coercion plans, quality rules and type maps",
    "data-viz": "visualisation plans, chart checks and chart budgets",
    "database": "deployment plans, schema checks and capacity budgets",
    "database-cli": "DB session plans and query safety checks",
    "database-research": "research plans, query-plan checks and compute budgets",
    "design-system": "design-token plans, component audits, table UI plans and contrast checks",
    "desktop-automation": "action plans, window maps, selector strategies and risk checks",
    "diagramming": "diagram plans, syntax checks and diagram budgets",
    "document-ai": "parse/layout/table plans, OCR budgets and field extraction plans",
    "e-invoicing-tax": "invoice formats, ID checks, tax calculation and FX conversion",
    "ecommerce-forms": "shop plans, form checks and order budgets",
    "editor-ide": "editor plans, plugin checks and editor budgets",
    "email-marketing": "campaign plans, list hygiene, send budgets and deliverability checks",
    "erp-suite": "module maps, ERP ledger plans, stock plans and payroll plans",
    "fintech": "ledger plans, payment checks and settlement budgets",
    "game-library": "library scans, metadata matching, playtime stats and save backups",
    "general": "planning, scoring and context compression",
    "graph-database": "graph queries, SPARQL plans, SHACL checks and schema design",
    "identity-access": "SSO plans, RBAC checks and token audits",
    "inference-serving": "capacity planning, quantisation plans and config review",
    "knowledge-ontology": "ontology checks, concept relations and schema maps",
    "kubernetes": "cluster/workload plans, manifest checks and capacity budgets",
    "learning-science": "spaced-repetition schedules, retention estimates, assessment and curriculum plans",
    "legaltech": "legal workflow plans, citation checks and legal document schemas",
    "long-context": "long-context probes, chunking and compression",
    "malware-analysis": "triage plans, sample checks and analysis budgets",
    "mcp-server": "MCP tool-surface mapping, risk review and argument plans",
    "memory": "ranking, chunking, temporal recall and compression",
    "messaging": "topology plans and delivery plans",
    "ml-framework": "ML plans, config checks and memory budgets",
    "mobile-security-re": "mobile assessment plans, build-manifest checks and budgets",
    "model-family": "model cards, config review, quantisation and training plans",
    "monitoring": "monitor plans, alert checks and monitor budgets",
    "multi-agent": "role plans, debate rounds, consensus checks and turn budgets",
    "network-ops": "capture plans, throughput plans and path analysis",
    "notebook": "notebook plans, kernel checks and reproducibility checks",
    "notes": "notes plans, markdown checks and notes budgets",
    "observability": "check plans, SLO plans and status-page plans",
    "osint": "footprint plans, username checks, metadata extraction and exposure scoring",
    "pdf-tooling": "PDF plans, structure checks and PDF budgets",
    "profiling": "profiling plans, hotspot reports, roofline checks and trace budgets",
    "prompt-optimization": "prompt scoring, search spaces, evolution and compression",
    "quant-finance": "portfolio optimisation, risk metrics, factor analysis and backtest statistics",
    "rag-graph": "routing, ranking, chunking and graph extraction",
    "rl-environment": "episode statistics, run comparison and rollout",
    "rule-engine": "rule matching, decision tables, CEL expressions and policy matrices",
    "runtime-security": "rule evaluation, log parsing and WAF plans",
    "sandbox-runtime": "sandbox plans, isolation checks, exec plans, mount and egress policy",
    "scaffolding": "project scaffold plans and template-variable plans",
    "scheduling": "cron checks, schedule plans, queue plans and retry policy",
    "search-engine": "index plans, index checks, index budgets and query matrices",
    "secrets-crypto": "secret plans, crypto plans, certificate plans and provenance plans",
    "secrets-privacy": "vault plans, vault checks and rotation budgets",
    "security-ops": "IOC extraction, engagement plans, finding triage, detonation plans and attack maps",
    "simulation": "ABM specs, queue statistics, ODE solving and experiment design",
    "social-capture": "media plans, transcript plans, profile exports and social search plans",
    "statistics": "analysis plans, assumption checks and power budgets",
    "supply-chain": "SBOM plans, vulnerability matching and policy gates",
    "terminal-shell": "shell plans, rc checks and shell budgets",
    "text-analytics": "topic, keyphrase, sentiment, dedup, spell and language analysis",
    "time-series": "feature extraction, motif scans, forecast plans and backtest statistics",
    "trading-infra": "FIX session plans, message checks and latency budgets",
    "vcs-release": "commit plans, changelogs, semver bumps, PR review and release plans",
    "vector-search": "ANN configuration, index plans, recall estimates and vector budgets",
    "vision-ocr": "OCR pipeline plans, input checks and throughput budgets",
    "voice-stack": "ASR/TTS plans, wake-word plans, assistant flows and speech alignment",
    "vpn-tunnel": "tunnel plans, tunnel checks and tunnel budgets",
    "web-archive": "WARC plans, replay plans, archive plans and page diffs",
    "web-extract": "text and link extraction, page metadata and HTML cleaning",
    "web-framework": "service plans, route checks and capacity budgets",
    "wiki": "wiki plans, markup checks and wiki budgets",
    "workflow-orchestration": "durable-execution plans, sagas, signal waits and orchestration checks",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def _check_domains() -> int:
    from brain.empire_repos import DOMAIN_OPS
    unknown = sorted({d for d in ub.DOMAIN_MAP.values() if d not in DOMAIN_OPS})
    if unknown:
        print("UNKNOWN DOMAINS (not in DOMAIN_OPS): %s" % ", ".join(unknown))
        return 1
    undescribed = sorted({d for d in ub.DOMAIN_MAP.values()
                          if d not in DOMAIN_PURPOSE})
    if undescribed:
        print("DOMAINS WITHOUT A CURATED PURPOSE: %s" % ", ".join(undescribed))
        return 1
    return 0


def _manifest_domains() -> dict:
    """Existing manifest rows already carry a curated domain — reuse it."""
    import json
    path = ROOT / "brain" / "data" / "empire_specs.json"
    try:
        with open(path, encoding="utf-8") as fh:
            return {str(r.get("slug", "")).lower(): str(r.get("domain") or "")
                    for r in json.load(fh) if isinstance(r, dict)}
    except Exception:  # noqa: BLE001
        return {}


def render() -> tuple[str, int]:
    rows = ub.repo_rows()
    existing = _manifest_domains()
    lines = [
        '"""Curated specs for Hassan\'s 1000-repo list (2026-12-16) — generated.',
        "",
        "Source: `brain/data/empire_user_list_1000_2026-12-16.txt` via",
        "`brain.user_batch_1000`.  Every row maps to a domain that exists in",
        "`brain.empire_repos.DOMAIN_OPS`, so the ops listed in each summary are the",
        "ones the shared engines actually execute.  Regenerate with",
        "`python scripts/gen_lesson_1000_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        "LIST_ID = \"1000\"",
        "COUNT = %d" % len(rows),
        "",
        "SPECS = {",
    ]
    missing = 0
    for row in rows:
        domain = row["domain"] or existing.get(row["slug_lower"], "")
        if not domain:
            # already-integrated repos keep the domain from their manifest row;
            # a repo that is genuinely new must not be silently guessed
            missing += 1
            continue
        name = row["name"]
        if name and name[0].islower() and name == name.lower():
            name = name[0].upper() + name[1:]
        owner = row["slug"].split("/", 1)[0]
        summary = "%s (%s) — %s." % (name, owner, _purpose(domain))
        lines.append("    %d: (%r, %r)," % (row["num"], domain, summary))
    lines.append("}")
    lines.append("")
    lines.append("EXTRA_OPS = {}")
    lines.append("")
    lines.append("")
    lines.append("def covered_user_numbers() -> list:")
    lines.append("    return sorted(SPECS)")
    lines.append("")
    lines.append("")
    lines.append("def status() -> dict:")
    lines.append("    from brain import user_batch_1000 as ub")
    lines.append("")
    lines.append("    rows = ub.repo_rows()")
    lines.append("    nums = [r[\"num\"] for r in rows]")
    lines.append("    curated = sorted(SPECS)")
    lines.append("    return {")
    lines.append("        \"list\": LIST_ID,")
    lines.append("        \"expected\": len(rows),")
    lines.append("        \"curated\": len(SPECS),")
    lines.append("        \"missing_numbers\": [n for n in nums if n not in SPECS],")
    lines.append("        \"out_of_range\": [n for n in curated if n not in nums],")
    lines.append("        \"domain_gaps\": ub.domain_gaps(),")
    lines.append("        \"domains\": len({d for d, _ in SPECS.values()}),")
    lines.append("    }")
    lines.append("")
    lines.append("")
    lines.append("__all__ = [\"SPECS\", \"EXTRA_OPS\", \"COUNT\", \"LIST_ID\",")
    lines.append("           \"covered_user_numbers\", \"status\"]")
    lines.append("")
    return "\n".join(lines), missing


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    if _check_domains():
        return 2
    text, missing = render()
    if missing:
        print("REFUSING: %d repos have no curated domain — fix DOMAIN_MAP first"
              % missing)
        return 3
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("lesson-1000 specs up to date (%d rows)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("lesson-1000 specs STALE")
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
