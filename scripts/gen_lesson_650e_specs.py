#!/usr/bin/env python3
"""Generate `brain/lesson_650e_specs.py` — curated domain + summary per row.

Curation is deterministic and auditable: the domain comes from the numbered
section of Hassan's tenth list (`brain.user_batch_650e.SECTION_RANGES` plus its
overrides) and the summary states exactly what OKTIMAS does natively with that
repo.  No capability is invented; every domain is a registered domain of
`brain.empire_repos` (this batch adds only `search-engine`).

    python scripts/gen_lesson_650e_specs.py --check
    python scripts/gen_lesson_650e_specs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650e as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650e_specs.py"

# domain -> what the native ops actually deliver for that kind of repo
DOMAIN_PURPOSE = {
    "agent-architecture": "multi-agent orchestration plans, tool-permission checks and token/cost budgets",
    "browser-automation": "browser/computer-use task plans, selector checks and step budgets",
    "desktop-automation": "desktop automation plans, accessibility-tree checks and action budgets",
    "benchmark": "eval-run plans, grader checks and cost/latency budgets",
    "training-systems": "distributed training plans, memory/throughput checks and compute budgets",
    "inference-serving": "serving topology plans, batching/latency checks and VRAM budgets",
    "ml-framework": "framework integration plans, op-coverage checks and memory budgets",
    "vision-models": "vision pipeline plans, dataset/label checks and compute budgets",
    "video": "video analytics pipeline plans, stream checks and throughput budgets",
    "code-intel": "code-model integration plans, context-window checks and token budgets",
    "rag-graph": "retrieval/graph plans, chunk/link checks and index budgets",
    "data-platform": "platform plans, table/config checks and capacity budgets",
    "bi-analytics": "dashboard/semantic-layer plans, metric checks and refresh budgets",
    "analytics": "event-analytics plans, schema checks and volume budgets",
    "workflow-orchestration": "pipeline/DAG plans, dependency checks and run budgets",
    "mlops-platform": "model lifecycle plans, artifact/registry checks and serving budgets",
    "model-family": "model integration plans, context/tool checks and inference budgets",
    "dashboard-app": "app/dashboard plans, widget checks and bundle budgets",
    "e-commerce": "storefront plans, catalog/checkout checks and bundle budgets",
    "web-framework": "service scaffold plans, route/middleware checks and bundle budgets",
    "docs-tooling": "docs site plans, link/nav checks and build budgets",
    "ui-components": "design-system adoption plans, token/a11y checks and bundle budgets",
    "web-framework-go": "Go service plans, route/config checks and binary budgets",
    "web-framework-rust": "Rust service plans, handler/config checks and binary budgets",
    "web-framework-jvm": "JVM service plans, route/DI checks and startup budgets",
    "web-framework-ruby-php": "Ruby/PHP app plans, route/ORM checks and request budgets",
    "web-framework-python": "Python service plans, route/ASGI checks and worker budgets",
    "web-framework-misc": "framework plans, route/config checks and bundle budgets",
    "mobile-framework": "app shell plans, platform-capability checks and size budgets",
    "desktop-app": "desktop app plans, packaging checks and size budgets",
    "database": "schema/index plans, migration checks and storage budgets",
    "messaging": "broker/topic plans, delivery checks and throughput budgets",
    "search-engine": "index plans, mapping checks and latency budgets",
    "vector-search": "index/collection plans, recall checks and memory budgets",
    "graph-database": "graph model plans, query checks and traversal budgets",
    "cloud-storage": "bucket/lakehouse plans, lifecycle checks and storage budgets",
    "container-build": "image build plans, layer checks and size budgets",
    "kubernetes": "workload plans, manifest checks and resource budgets",
    "security-ops": "security control plans, policy checks and coverage budgets",
    "observability": "telemetry plans, pipeline checks and cardinality budgets",
    "iac-terraform": "module plans, plan-review checks and cost budgets",
    "identity-access": "authn/authz plans, policy checks and session budgets",
    "dfir-forensics": "investigation plans, evidence checks and time budgets",
    "payments-ledger": "payment flow plans, ledger/idempotency checks and fee budgets",
    "accounting": "bookkeeping plans, ledger checks and reconciliation budgets",
    "erp-suite": "ERP module plans, data-model checks and rollout budgets",
    "crm-helpdesk": "CRM/helpdesk plans, pipeline checks and SLA budgets",
    "scheduling": "booking/calendar plans, availability checks and capacity budgets",
    "email-marketing": "campaign plans, deliverability checks and send budgets",
    "rtc-media": "realtime media plans, codec/SFU checks and bandwidth budgets",
    "notification": "notification routing plans, dedupe checks and rate budgets",
    "test-automation": "test-suite plans, flake checks and runtime budgets",
    "baas-cms": "backend/CMS plans, schema/auth checks and quota budgets",
    "orm-migration": "migration plans, drift checks and lock-time budgets",
    "vpn-tunnel": "tunnel/overlay plans, peer-config checks and throughput budgets",
    "dns-server": "zone/resolver plans, record checks and query budgets",
    "dns-proxy": "filtering/resolver plans, blocklist checks and cache budgets",
    "iot-home": "device/automation plans, entity checks and message budgets",
    "serverless": "function plans, runtime/limit checks and cost budgets",
    "general": "native planning, validation and estimation ops over the public contract",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def _name(row: dict) -> str:
    raw = row["slug"].split("/", 1)[1]
    name = row.get("listed", "").split("/")[-1] or raw
    name = name.replace("-", " ").replace("_", " ").strip()
    return name.title() if name else raw


def render() -> str:
    rows = ub.repo_rows()
    lines = [
        '"""Curated specs for Hassan\'s tenth list (650 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650e.txt` via `brain.user_batch_650e`.",
        "Every row maps to one of the registered domains; the summary says exactly",
        "what the native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_650e_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650e"',
        "COUNT = %d" % len(rows),
        "",
        "SPECS = {",
    ]
    for row in rows:
        domain = ub.domain_for(row["num"])
        owner = row["slug"].split("/", 1)[0]
        summary = "%s (%s) — %s." % (_name(row), owner, _purpose(domain))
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
    lines.append("    from brain import user_batch_650e as ub")
    lines.append("")
    lines.append('    repo = ub.repo_rows()')
    lines.append('    nums = [r["num"] for r in repo]')
    lines.append('    slugs = [r["slug_lower"] for r in repo] if repo and "slug_lower" in repo[0] else [r["slug"].lower() for r in repo]')
    lines.append("    dups = sorted({s for s in slugs if slugs.count(s) > 1})")
    lines.append("    return {")
    lines.append('        "list": LIST_ID,')
    lines.append('        "expected": len(repo),')
    lines.append('        "curated": len(SPECS),')
    lines.append('        "missing_numbers": [n for n in nums if n not in SPECS],')
    lines.append('        "out_of_range": [n for n in SPECS if n not in nums],')
    lines.append('        "duplicate_slugs": len(dups),')
    lines.append('        "domains": len({d for d, _ in SPECS.values()}),')
    lines.append("    }")
    lines.append("")
    lines.append("")
    lines.append('__all__ = ["SPECS", "EXTRA_OPS", "COUNT", "LIST_ID",')
    lines.append('           "covered_user_numbers", "status"]')
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("lesson-650e specs up to date")
        return 0
    if args.check:
        print("lesson-650e specs STALE")
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
