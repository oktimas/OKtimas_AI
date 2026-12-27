#!/usr/bin/env python3
"""Generate curated specs for batch 650j (Hassan's twelfth list, 650 rows).

Every resolved row gets `(domain, summary)`.  The domain comes from
`brain.user_batch_650j` (section ranges + explicit overrides); the summary comes
from a per-domain stem that states what the native ops actually deliver.  No
stem ever claims that upstream code runs — the programme's tier is
native-offline planning/validation, and the text says exactly that.

Rows with no verified upstream get no spec (reported, never invented).

Run:
    python scripts/gen_lesson_650j_specs.py            # write the module
    python scripts/gen_lesson_650j_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650j as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650j_specs.py"

S = "{name} ({owner}) — "

STEMS = {
    "ml-framework": S + "tensor/layer shape plan, dtype+memory budget and autograd-safety check.",
    "training-systems": S + "training config review, shard/parallel plan and throughput budget.",
    "peft-quantization": S + "adapter/quant plan, rank+precision choice and memory/quality trade-off.",
    "inference-serving": S + "serving capacity plan, quantization choice and latency/VRAM budget.",
    "ai-gateway": S + "model routing, fallback chain, retry/rate-limit policy and per-call cost estimate.",
    "image": S + "generation/enhance plan, sampler schedule and augmentation budget.",
    "datasets": S + "dataset card, split plan, dedup policy and licence check.",
    "benchmark": S + "grading plan, metric definitions and report aggregation.",
    "agent-sdk": S + "agent spec, tool schema, handoff plan and per-run cost budget.",
    "rag-graph": S + "retrieval routing, chunking, ranking and graph extraction plan.",
    "memory": S + "memory ranking, chunking, decay policy and context-compression budget.",
    "observability": S + "instrumentation plan, SLO policy and trace/log retention budget.",
    "cloud-sdk": S + "provider capability matrix, auth flow check and quota/region plan.",
    "dataviz": S + "chart spec, axis/scale check and render budget.",
    "web-framework-python": S + "route map, request/response schema and async-safety review.",
    "http-client": S + "client policy, retry/backoff, timeout and connection-pool review.",
    "frontend-framework": S + "component tree, state plan, bundle budget and render check.",
    "workflow-orchestration": S + "durable execution plan, saga/compensation and signal-wait checks.",
    "web-framework-go": S + "route map, middleware order, context/timeout policy and goroutine budget.",
    "rust-ecosystem": S + "crate graph, feature flags and build/release plan.",
    "web-framework-jvm": S + "bean/route map, DI scope check and startup budget.",
    "web-framework-ruby-php": S + "route/controller map, migration plan and query-budget check.",
    "web-framework-rust": S + "route/handler map, extractor check and async/backpressure budget.",
    "kubernetes": S + "manifest plan, RBAC/namespace check, resource limits and rollout strategy.",
    "iac-terraform": S + "resource graph, state/plan review, drift check and blast-radius estimate.",
    "secrets-scan": S + "scan policy, secret-class coverage and CI gate plan.",
    "database": S + "schema/index plan, query cost estimate and backup/restore check.",
    "messaging": S + "topology plan, delivery guarantee and retention/partition budget.",
    "network-privacy": S + "overlay plan, DNS privacy check and node/key inventory review.",
    "identity-access": S + "client/scope plan, token lifetime and policy-model check.",
    "fintech": S + "API capability map, idempotency plan, PCI/PII boundary and sandbox check.",
    "e-commerce": S + "store plan, catalog check and order/checkout budget.",
    "crm-helpdesk": S + "pipeline plan, SLA check and ticket-volume budget.",
    "accounting": S + "ledger balance, invoice plan and reconciliation.",
    "chat-fediverse": S + "room/space topology, federation check and retention policy.",
    "rtc-media": S + "SFU plan, codec matrix and bandwidth budget.",
    "asr-speech": S + "ASR engine plan, WER budget and audio quality check.",
    "voice-stack": S + "TTS/voice plan, latency budget and prosody/quality check.",
    "iot-home": S + "device plan, protocol check and event budget.",
    "robotics-middleware": S + "ROS graph plan, QoS profile, TF tree check and launch plan.",
    "game-engine": S + "engine plan, frame/profile budget and asset pipeline check.",
    "video": S + "transcode plan, codec/container matrix and storage budget.",
    "notes": S + "vault/notebook plan, link graph check and sync/conflict policy.",
    "clinical-informatics": S + "HL7/FHIR checks, DICOM plan and terminology mapping.",
    "lms-platform": S + "course plan, enrolment check and grading/assessment policy.",
    "geo-spatial": S + "CRS/projection check, tile/layer plan and index budget.",
    "3d-cad": S + "geometry plan, unit/tolerance check and export-format review.",
    "simulation": S + "solver plan, timestep/stability check and resource budget.",
    "astro-science": S + "ephemeris/coordinate plan, unit check and observation budget.",
    "optimization": S + "model formulation, solver choice, tolerance and objective sanity check.",
    "mlops-platform": S + "pipeline plan, artifact lineage and promotion-gate review.",
    "bi-analytics": S + "dashboard plan, metric definition check and refresh budget.",
    "notebook": S + "notebook/kernel plan, cell dependency check and execution budget.",
    "terminal-shell": S + "shell/tool plan, safety check and startup budget.",
    "graphql-api": S + "schema plan, resolver check and query-depth limit.",
    "orm-migration": S + "model map, migration plan and rollback check.",
    "serialization": S + "schema/encoding plan, compatibility check and payload budget.",
    "config-cli": S + "flag/env map, precedence check and help-text plan.",
    "resilience": S + "retry/backoff/circuit plan and failure-mode review.",
    "data-synthesis": S + "generation plan, coverage check and duplication policy.",
    "testing": S + "test plan, fixture budget and coverage-gap check.",
    "code-quality": S + "lint/format rule plan, autofix policy and CI gate.",
    "async-runtime": S + "task/loop plan, concurrency limit and blocking-call review.",
    "task-queue": S + "queue plan, worker sizing and retry policy.",
    "scheduling": S + "schedule/cron plan, timezone check and retry policy.",
    "web-extract": S + "selector plan, robots/rate policy and schema extraction check.",
    "browser-automation": S + "step plan, session/stealth budget and selector robustness.",
    "ui-components": S + "component API plan, a11y check and bundle budget.",
    "js-build": S + "build plan, chunk/split strategy and bundle budget.",
    "data-validation": S + "expectation suite plan, freshness check and failure policy.",
    "api-contract": S + "spec/contract plan, compatibility check and versioning policy.",
    "web-framework-misc": S + "route map, middleware plan and runtime budget.",
    "rule-engine": S + "state-machine plan, transition coverage and guard check.",
    "web-animation": S + "motion spec, frame budget and reduced-motion policy.",
    "css-framework": S + "design-token plan, utility coverage and purge/bundle check.",
    "icon-library": S + "icon set plan, licence check and tree-shaking budget.",
    "web-3d": S + "scene graph plan, draw-call/shader budget and asset weight check.",
    "diagramming": S + "canvas/scene plan, node-edge schema and export check.",
    "notification": S + "channel plan, dedup rules, escalation ladder and quiet hours.",
    "fast-serde": S + "format plan, schema compatibility check and throughput budget.",
    "desktop-app": S + "window/process plan, IPC boundary and packaging check.",
    "build-package": S + "dependency graph, lockfile policy and publish/release plan.",
    "baas-cms": S + "collection/schema plan, permission check and storage budget.",
    "container-build": S + "image plan, layer-cache strategy and size/scan budget.",
    "dev-toolchain": S + "portal/catalog plan, ownership map and plugin budget.",
    "monitoring": S + "probe plan, alert routing and retention budget.",
    "ci-provisioning": S + "target/inventory plan, dry-run check and idempotency review.",
    "secrets-crypto": S + "secret path plan, seal/unseal policy and rotation check.",
    "graph-database": S + "label/relationship plan, index check and traversal budget.",
    "data-platform": S + "table design, partition/compaction plan and query cost estimate.",
    "dataframe": S + "column plan, dtype check and memory budget.",
    "time-series": S + "retention/hypertable plan, rollup policy and query budget.",
    "vector-search": S + "index plan, recall estimate and memory budget.",
    "search-engine": S + "index/mapping plan, analyzer check and query budget.",
    "vpn-tunnel": S + "tunnel/peer plan, key-route check and throughput budget.",
    "dns-server": S + "zone/record plan, resolver policy and query budget.",
    "dns-proxy": S + "blocklist plan, upstream policy and query-log budget.",
    "supply-chain": S + "signature/attestation plan, provenance check and policy gate.",
    "web-pentest": S + "engagement scope, technique plan and authorisation check.",
    "osint": S + "enumeration plan, source-quality check and rate policy.",
    "network-ops": S + "device/inventory plan, config-diff check and rollback policy.",
    "security-ops": S + "detection plan, coverage map and response playbook check.",
    "dfir-forensics": S + "collection plan, evidence-integrity check and timeline budget.",
    "payments-ledger": S + "ledger plan, double-entry check and reconciliation policy.",
    "crypto-lib": S + "market/venue plan, rate-limit check and order-type review.",
    "trading-infra": S + "engine plan, risk limits and backtest-budget check.",
    "quant-finance": S + "factor/universe plan, lookahead check and cost model.",
    "erp-suite": S + "module map, ledger plan, stock plan and payroll/HR budget.",
    "email-marketing": S + "campaign plan, list hygiene, send budget and deliverability check.",
    "telecom-oss": S + "number/route plan, messaging policy and per-message cost estimate.",
    "home-automation": S + "entity/automation plan, device check and trigger budget.",
    "embedded-firmware": S + "board/toolchain plan, flash-size and pin/power check.",
    "lora-zigbee": S + "mesh plan, channel/key check and device-pairing policy.",
    "os-kernel": S + "image/kernel plan, driver check and boot budget.",
    "autonomy-stack": S + "flight/vehicle plan, mode check and failsafe review.",
    "navigation-sim": S + "world/scene plan, sensor check and sim-time budget.",
    "physics-engine": S + "solver plan, contact/material check and step budget.",
    "rl-environment": S + "env spec, reward-shape check and rollout budget.",
    "rl-library": S + "algorithm plan, policy/value check and sample budget.",
    "3d-reconstruction": S + "capture plan, pose/intrinsics check and dense-model budget.",
    "media-libs": S + "codec/container plan, filter graph check and encode budget.",
    "video-editing": S + "timeline plan, render budget and export-preset check.",
    "self-hosting": S + "service plan, storage/backup policy and exposure check.",
    "photo-management": S + "library plan, metadata schema and dedup policy.",
    "pdf-tooling": S + "ingest plan, OCR policy and field-extraction check.",
    "quality-management": S + "asset/inventory plan, audit trail and compliance check.",
    "learning-science": S + "review schedule, retention estimate and assessment plan.",
    "map-viz": S + "layer plan, projection check and render budget.",
    "bim-plm": S + "model/IFC plan, level-of-detail check and clash-review budget.",
    "cfd": S + "mesh plan, solver/turbulence choice and convergence budget.",
    "materials-md": S + "force-field plan, ensemble check and timestep budget.",
    "cheminformatics": S + "molecule plan, descriptor check and conformer budget.",
    "bioinformatics": S + "workflow plan, reference/index check and compute budget.",
    "single-cell": S + "matrix plan, QC thresholds and normalisation check.",
    "space-flight": S + "orbit/propagation plan, frame check and event budget.",
    "hpc": S + "job plan, resource request and scaling-efficiency check.",
    "dashboard-app": S + "app plan, widget/data-source check and refresh budget.",
    "editor-ide": S + "workspace plan, extension/LSP check and startup budget.",
    "vcs-release": S + "repo flow plan, branch/tag policy and release checklist.",
    "docs-tooling": S + "docs site plan, link/build check and page matrix.",
}

NAME_OVERRIDE = {
    "pytorch/pytorch": "PyTorch",
    "tensorflow/tensorflow": "TensorFlow",
    "huggingface/transformers": "transformers",
    "kubernetes/kubernetes": "Kubernetes",
    "onnx/onnx": "onnx",
}


def display(slug: str) -> str:
    if slug in NAME_OVERRIDE:
        return NAME_OVERRIDE[slug]
    return slug.partition("/")[2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    specs: dict[int, tuple[str, str]] = {}
    unknown: list[str] = []
    for row in ub.repo_rows():
        domain = ub.domain_for(row["num"])
        stem = STEMS.get(domain)
        if stem is None:
            unknown.append(f"{row['num']}:{domain}")
            continue
        owner = row["slug"].partition("/")[0]
        specs[row["num"]] = (domain, stem.format(name=display(row["slug"]), owner=owner))

    print(f"rows: {len(ub.rows())} | resolved: {len(ub.repo_rows())} | specs: {len(specs)}")
    if unknown:
        print("MISSING STEM for domains:", sorted({u.split(':')[1] for u in unknown}))
        print("  example rows:", unknown[:10])
        return 2
    if args.check:
        print("check only: nothing written")
        return 0

    lines = [
        '"""Curated specs for Hassan\'s twelfth list (650 rows, 2026-12-16) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650j.txt` via `brain.user_batch_650j`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650j"',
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
