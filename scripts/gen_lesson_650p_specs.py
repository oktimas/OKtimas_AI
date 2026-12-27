#!/usr/bin/env python3
"""Generate curated specs for Hassan's "-pro" list (#1-#650p, 2026-12-18).

Every row that resolves to a verified repo gets `(domain, summary)`.  The domain
comes from `brain.user_batch_650p` (section ranges + explicit overrides, all
existing vocabulary — this batch adds no engines).  The summary comes from a
per-domain stem that says what the native ops actually deliver; domains without
a curated stem get a sentence built from the real op names in
`brain.empire_repos.DOMAIN_OPS`, so no sentence can claim a capability that is
not registered.

Rows with no verifiable upstream repo get no spec (they stay visible through
`tool_user_batch_650p("unresolved")`).

Run:
    python scripts/gen_lesson_650p_specs.py            # write the module
    python scripts/gen_lesson_650p_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402
from brain import user_batch_650p as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650p_specs.py"

STEMS = {
    "agent-sdk": "{name} ({owner}) — agent spec, tool schema, handoff plan and per-run cost budget.",
    "multi-agent": "{name} ({owner}) — role graph, turn budget, arbitration and convergence checks.",
    "agent-harness": "{name} ({owner}) — run loop plan, edit/test budget and sandbox risk review.",
    "agent-workflow": "{name} ({owner}) — graph plan, node contract check and durable-run budget.",
    "ui-components": "{name} ({owner}) — component plan, layout check and render budget.",
    "browser-automation": "{name} ({owner}) — automation step plan, session/stealth budget and selector robustness.",
    "computer-use": "{name} ({owner}) — screen action plan, element map and risk check before input.",
    "sandbox-runtime": "{name} ({owner}) — sandbox profile, resource limits and egress policy review.",
    "ai-gateway": "{name} ({owner}) — model routing, fallback chain, retry/rate-limit policy and per-call cost estimate.",
    "rag-graph": "{name} ({owner}) — retrieval routing, chunking, ranking and graph extraction for RAG.",
    "memory": "{name} ({owner}) — memory ranking, chunking, temporal decay and context compression.",
    "graph-database": "{name} ({owner}) — graph schema, traversal plan and index/cardinality budget.",
    "vector-search": "{name} ({owner}) — ANN index planning, recall estimate and vector-memory budget.",
    "search-engine": "{name} ({owner}) — index mapping, query plan and relevance/refresh budget.",
    "benchmark": "{name} ({owner}) — grading, report aggregation and answer normalization.",
    "observability": "{name} ({owner}) — check plan, SLO policy and incident/status-page plan.",
    "llm-security": "{name} ({owner}) — injection probe plan, refusal check and attack-success budget.",
    "prompt-optimization": "{name} ({owner}) — prompt program plan, metric definition and optimisation budget.",
    "web-framework-python": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "web-framework": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "web-framework-go": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "web-framework-rust": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "web-framework-jvm": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "web-framework-ruby-php": "{name} ({owner}) — route plan, middleware chain and request budget.",
    "graphql-api": "{name} ({owner}) — schema plan, resolver budget and depth/complexity check.",
    "api-contract": "{name} ({owner}) — contract plan, compatibility check and codegen budget.",
    "orm-migration": "{name} ({owner}) — model plan, migration safety check and index budget.",
    "http-client": "{name} ({owner}) — request plan, retry/timeout policy and connection budget.",
    "data-validation": "{name} ({owner}) — schema plan, constraint check and validation budget.",
    "terminal-shell": "{name} ({owner}) — command plan, flag/argument check and exit-code policy.",
    "dev-toolchain": "{name} ({owner}) — toolchain plan, task graph and cache budget.",
    "test-automation": "{name} ({owner}) — test plan, property/mutation plan and fixture budget.",
    "code-quality": "{name} ({owner}) — lint/format plan, rule budget and diff check.",
    "task-queue": "{name} ({owner}) — queue plan, worker sizing, retry policy and idempotency check.",
    "web-extract": "{name} ({owner}) — crawl plan, selector robustness and rate budget.",
    "python-packaging": "{name} ({owner}) — package plan, dependency resolution and lock budget.",
    "profiling": "{name} ({owner}) — profiling plan, allocation budget and hotspot report.",
    "data-synthesis": "{name} ({owner}) — fixture plan, locale rules and uniqueness budget.",
    "datetime": "{name} ({owner}) — timezone-safe parse plan, duration math and DST check.",
    "scheduling": "{name} ({owner}) — schedule/cron plan, queue sizing and retry policy.",
    "storage-virtualization": "{name} ({owner}) — cache/store plan, eviction policy and size budget.",
    "dataframe": "{name} ({owner}) — frame plan, join/partition strategy and memory budget.",
    "data-profiling": "{name} ({owner}) — profile plan, column statistics and report budget.",
    "anomaly-detection": "{name} ({owner}) — detector plan, threshold policy and false-positive budget.",
    "recommender-systems": "{name} ({owner}) — candidate plan, ranking check and cold-start budget.",
    "identity-access": "{name} ({owner}) — auth/authorization plan, token lifetime and policy check.",
    "ui-framework": "{name} ({owner}) — component/state plan, render check and bundle budget.",
    "web-animation": "{name} ({owner}) — motion plan, frame budget and reduced-motion check.",
    "css-framework": "{name} ({owner}) — design-token plan, class budget and purge check.",
    "design-system": "{name} ({owner}) — token plan, component matrix and story coverage.",
    "icon-library": "{name} ({owner}) — icon set plan, tree-shaking check and bundle budget.",
    "data-viz": "{name} ({owner}) — chart plan, scale/domain check and render budget.",
    "web-3d": "{name} ({owner}) — scene plan, asset budget and draw-call estimate.",
    "diagramming": "{name} ({owner}) — canvas plan, shape model and export budget.",
    "messaging": "{name} ({owner}) — topology plan, delivery-guarantee check and backpressure budget.",
    "email-server": "{name} ({owner}) — mail flow plan, SPF/DKIM/DMARC check and mailbox budget.",
    "image": "{name} ({owner}) — image pipeline plan, format/resolution budget and quality check.",
    "rich-text-editor": "{name} ({owner}) — document model plan, schema check and history budget.",
    "secrets-crypto": "{name} ({owner}) — key/id plan, entropy check and rotation policy.",
    "frontend-framework": "{name} ({owner}) — render strategy plan, route budget and hydration check.",
    "mobile-framework": "{name} ({owner}) — app plan, platform check and build budget.",
    "js-toolchain": "{name} ({owner}) — workspace plan, dependency graph and install budget.",
    "js-build": "{name} ({owner}) — build graph plan, cache strategy and bundle budget.",
    "config-cli": "{name} ({owner}) — command/tree plan, config precedence check and help surface.",
    "database": "{name} ({owner}) — schema/index plan, query cost estimate and backup policy.",
    "data-platform": "{name} ({owner}) — table design, partition/compaction plan and query cost estimate.",
    "serialization": "{name} ({owner}) — codec plan, schema-evolution check and size budget.",
    "go-ecosystem": "{name} ({owner}) — module plan, dependency check and build budget.",
    "async-runtime": "{name} ({owner}) — task plan, cancellation policy and concurrency budget.",
    "rust-ecosystem": "{name} ({owner}) — crate plan, feature-flag check and build budget.",
    "ml-framework": "{name} ({owner}) — model/tensor plan, memory budget and inference check.",
    "monitoring": "{name} ({owner}) — probe plan, alert policy and retention budget.",
    "editor-ide": "{name} ({owner}) — workspace plan, keymap/buffer budget and plugin surface.",
    "secrets-scan": "{name} ({owner}) — scan plan, rule set and false-positive budget.",
    "network-ops": "{name} ({owner}) — topology plan, policy check and throughput budget.",
    "crypto-lib": "{name} ({owner}) — TLS/key plan, cipher policy and handshake budget.",
    "templating": "{name} ({owner}) — template plan, escaping check and render budget.",
    "math-symbolic": "{name} ({owner}) — matrix/symbol plan, precision check and compute budget.",
    "graph-analytics": "{name} ({owner}) — graph algorithm plan, complexity check and memory budget.",
    "desktop-app": "{name} ({owner}) — window plan, IPC surface and bundle budget.",
    "compiler": "{name} ({owner}) — compile plan, target matrix and build-time budget.",
    "dependency-graph": "{name} ({owner}) — graph plan, cycle check and resolution budget.",
    "backup-storage": "{name} ({owner}) — backup plan, retention policy and restore drill.",
    "media-libs": "{name} ({owner}) — codec plan, format matrix and bitrate budget.",
    "container-build": "{name} ({owner}) — image plan, layer cache strategy and size budget.",
    "dashboard-app": "{name} ({owner}) — panel plan, data wiring check and refresh budget.",
    "baas-cms": "{name} ({owner}) — collection/schema plan, permission check and storage budget.",
    "office-docs": "{name} ({owner}) — document plan, formula/reference check and export budget.",
    "fintech": "{name} ({owner}) — money plan, rounding/currency check and ledger budget.",
    "docs-tooling": "{name} ({owner}) — docs site plan, link/build check and page matrix.",
    "time-series": "{name} ({owner}) — hypertable plan, retention/compression policy and query budget.",
    "cloud-storage": "{name} ({owner}) — bucket plan, lifecycle policy and egress budget.",
    "workflow-orchestration": "{name} ({owner}) — durable execution plan, saga/compensation and signal-wait checks.",
    "bi-analytics": "{name} ({owner}) — dashboard plan, metric definition check and refresh budget.",
    "notebook": "{name} ({owner}) — notebook plan, kernel/resource check and cell budget.",
    "catalog-registry": "{name} ({owner}) — catalog plan, ownership check and discovery budget.",
    "kubernetes": "{name} ({owner}) — workload plan, resource/quota check and rollout policy.",
    "cicd-pipeline": "{name} ({owner}) — pipeline plan, gate check and runner budget.",
    "pki-ca": "{name} ({owner}) — CA plan, certificate lifetime and renewal check.",
    "iac-terraform": "{name} ({owner}) — infra plan, state/drift check and blast-radius review.",
    "supply-chain": "{name} ({owner}) — artifact plan, signature/provenance check and SBOM budget.",
    "vuln-management": "{name} ({owner}) — scan plan, severity triage and remediation budget.",
    "security-ops": "{name} ({owner}) — tooling plan, scope check and engagement budget.",
    "edr-telemetry": "{name} ({owner}) — telemetry plan, query pack and retention budget.",
    "vuln-lab": "{name} ({owner}) — lab plan, challenge matrix and isolation check.",
    "compliance-audit": "{name} ({owner}) — policy plan, control mapping and evidence budget.",
    "runtime-security": "{name} ({owner}) — runtime rule plan, syscall coverage and alert budget.",
    "payments-ledger": "{name} ({owner}) — payment plan, idempotency check and reconciliation.",
    "trading-infra": "{name} ({owner}) — market-data plan, order-risk check and backtest budget (paper only).",
    "quant-finance": "{name} ({owner}) — strategy plan, risk/position sizing and backtest budget.",
    "accounting": "{name} ({owner}) — ledger balance, invoice plan and reconciliation.",
    "e-invoicing-tax": "{name} ({owner}) — invoice plan, tax/format check and numbering policy.",
    "erp-suite": "{name} ({owner}) — module map, ledger plan, stock plan and payroll/HR budget.",
    "e-commerce": "{name} ({owner}) — store plan, catalog check and order/checkout budget.",
    "crm-helpdesk": "{name} ({owner}) — pipeline plan, SLA check and ticket volume budget.",
    "email-marketing": "{name} ({owner}) — campaign plan, list hygiene, send budget and deliverability check.",
    "telecom-oss": "{name} ({owner}) — call/SMS plan, route policy and channel budget.",
    "rtc-media": "{name} ({owner}) — SFU plan, codec matrix and bandwidth budget.",
    "asr-speech": "{name} ({owner}) — ASR engine plan, WER budget and audio quality check.",
    "voice-stack": "{name} ({owner}) — ASR/TTS plan, wake-word budget and voice-assistant turn design.",
    "notification": "{name} ({owner}) — channel plan, dedup rules, escalation ladder and quiet hours.",
    "home-automation": "{name} ({owner}) — automation plan, entity map and trigger budget.",
    "iot-home": "{name} ({owner}) — device plan, protocol check and event budget.",
    "embedded-firmware": "{name} ({owner}) — firmware plan, board matrix and flash budget.",
    "autonomy-stack": "{name} ({owner}) — vehicle plan, flight-mode check and safety budget.",
    "robotics-middleware": "{name} ({owner}) — ROS graph plan, QoS profile, TF tree check and launch plan.",
    "simulation": "{name} ({owner}) — scene plan, physics-step budget and solver check.",
    "game-engine": "{name} ({owner}) — engine plan, frame/profile budget and asset pipeline check.",
    "3d-cad": "{name} ({owner}) — model plan, feature tree check and export budget.",
    "3d-reconstruction": "{name} ({owner}) — reconstruction plan, point-cloud budget and mesh quality check.",
    "video-editing": "{name} ({owner}) — edit/timeline plan and render budget.",
    "self-hosting": "{name} ({owner}) — deployment plan, service matrix and resource budget.",
    "photo-management": "{name} ({owner}) — library plan, metadata schema and dedup policy.",
    "document-ai": "{name} ({owner}) — parsing plan, layout/table audit, OCR budget and field extraction.",
    "notes": "{name} ({owner}) — note graph plan, sync policy and search budget.",
    "geo-spatial": "{name} ({owner}) — layer plan, projection check and tile/render budget.",
    "bim-plm": "{name} ({owner}) — IFC plan, model validation and quantity budget.",
    "cfd": "{name} ({owner}) — mesh plan, solver settings and compute budget.",
    "cheminformatics": "{name} ({owner}) — molecule plan, descriptor check and conformer budget.",
    "bioinformatics": "{name} ({owner}) — sequence plan, alignment budget and pipeline check.",
    "single-cell": "{name} ({owner}) — matrix plan, normalisation check and cluster budget.",
    "astro-science": "{name} ({owner}) — observation plan, coordinate check and reduction budget.",
    "astronomy": "{name} ({owner}) — sky plan, ephemeris check and render budget.",
    "optimization": "{name} ({owner}) — model plan, solver choice and search budget.",
    "hpc": "{name} ({owner}) — cluster plan, parallelism check and resource budget.",
    "mlops-platform": "{name} ({owner}) — run plan, registry/feature check and tracking budget.",
    "clinical-informatics": "{name} ({owner}) — HL7/FHIR checks, DICOM plan and terminology mapping.",
    "lms-platform": "{name} ({owner}) — course plan, enrolment check and grading budget.",
    "learning-science": "{name} ({owner}) — spaced-repetition schedule, retention estimate and assessment plan.",
}


def display(slug: str) -> str:
    name = slug.partition("/")[2]
    return name


def summary_for(slug: str, domain: str) -> str:
    owner = slug.partition("/")[0]
    stem = STEMS.get(domain)
    if stem:
        return stem.format(name=display(slug), owner=owner)
    ops = [o for o in er.DOMAIN_OPS.get(domain, []) if o != "demo"][:4]
    op_text = ", ".join(ops) if ops else "planning"
    return f"{display(slug)} ({owner}) — native ops: {op_text}."


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    specs: dict[int, tuple[str, str]] = {}
    fallback: list[str] = []
    for row in ub.repo_rows():
        domain = ub.domain_for(row["num"])
        if domain not in STEMS:
            fallback.append(f"{row['num']}:{domain}")
        specs[row["num"]] = (domain, summary_for(row["slug"], domain))

    print(f"rows: {len(ub.rows())} | resolved: {len(ub.repo_rows())} | specs: {len(specs)}")
    print(f"domains using ops-derived stems: {len(fallback)}")
    if args.check:
        print("check only: nothing written")
        return 0

    lines = [
        '"""Curated specs for Hassan\'s "-pro" list (650 rows, 2026-12-18) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650p.txt` via `brain.user_batch_650p`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650p"',
        f"COUNT = {len(specs)}",
        "",
        "SPECS = {",
    ]
    for num in sorted(specs):
        domain, summary = specs[num]
        lines.append(f"    {num}: ({domain!r}, {summary!r}),")
    lines += ["}", "", '__all__ = ["LIST_ID", "COUNT", "SPECS"]', ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
