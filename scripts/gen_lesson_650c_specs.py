#!/usr/bin/env python3
"""Generate curated specs for Hassan's eighth list (#1-#650, 2026-12-10).

Every row that resolves to a verified repo gets `(domain, summary)`.  The domain
comes from `brain.user_batch_650c` (section ranges + explicit overrides), the
summary from a per-domain stem that says what the native ops actually deliver —
never a fake claim.  Rows with no verifiable upstream repo get no spec.

Run:
    python scripts/gen_lesson_650c_specs.py            # write the module
    python scripts/gen_lesson_650c_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650c_specs.py"

STEMS = {
    "inference-serving": "{name} ({owner}) — serving capacity, quantization and config review for model endpoints.",
    "ai-gateway": "{name} ({owner}) — model routing, fallback chain, retry/rate-limit policy and per-call cost estimate.",
    "agent-sdk": "{name} ({owner}) — agent spec, tool schema, handoff plan and per-run cost budget.",
    "training-systems": "{name} ({owner}) — training config review, parallel plan and throughput/memory budget.",
    "benchmark": "{name} ({owner}) — grading, report aggregation, needle probes and answer normalization.",
    "rag-graph": "{name} ({owner}) — retrieval routing, chunking, ranking and graph extraction for RAG.",
    "vector-search": "{name} ({owner}) — ANN index planning, recall estimate and vector-memory budget.",
    "document-ai": "{name} ({owner}) — parsing plan, layout/table audit, OCR budget and field extraction.",
    "memory": "{name} ({owner}) — memory ranking, chunking, temporal decay and context compression.",
    "mcp-server": "{name} ({owner}) — MCP tool surface, argument plan and risk review before exposure.",
    "workflow-orchestration": "{name} ({owner}) — durable execution plan, saga/compensation and signal-wait checks.",
    "data-platform": "{name} ({owner}) — table design, partition/compaction plan and query cost estimate.",
    "bi-analytics": "{name} ({owner}) — dashboard plan, metric definition check and refresh budget.",
    "baas-cms": "{name} ({owner}) — collection/schema plan, permission check and storage budget.",
    "docs-tooling": "{name} ({owner}) — docs site plan, link/build check and page matrix.",
    "spreadsheet": "{name} ({owner}) — sheet layout plan, formula dependency check and range/pivot planning.",
    "erp-suite": "{name} ({owner}) — module map, ledger plan, stock plan and payroll/HR budget.",
    "e-commerce": "{name} ({owner}) — store plan, catalog check and order/checkout budget.",
    "crm-helpdesk": "{name} ({owner}) — pipeline plan, SLA check and ticket volume budget.",
    "scheduling": "{name} ({owner}) — schedule/cron plan, queue sizing and retry policy.",
    "email-marketing": "{name} ({owner}) — campaign plan, list hygiene, send budget and deliverability check.",
    "messaging": "{name} ({owner}) — topology plan and delivery-guarantee check for chat/bot traffic.",
    "analytics": "{name} ({owner}) — event plan, funnel analysis and attribution planning.",
    "feature-flags": "{name} ({owner}) — flag plan, rollout percentage, variant assignment and exposure audit.",
    "observability": "{name} ({owner}) — check plan, SLO policy and status-page plan.",
    "clinical-informatics": "{name} ({owner}) — HL7/FHIR checks, DICOM plan and terminology mapping.",
    "learning-science": "{name} ({owner}) — spaced-repetition schedule, retention estimate and assessment plan.",
    "civic-tech": "{name} ({owner}) — civic data plan, participation check and community budget.",
    "image": "{name} ({owner}) — generation/enhance plan and augmentation budget.",
    "voice-stack": "{name} ({owner}) — ASR/TTS plan, wake-word budget and voice-assistant turn design.",
    "asr-speech": "{name} ({owner}) — ASR engine plan, WER budget and audio quality check.",
    "browser-automation": "{name} ({owner}) — automation step plan, stealth/session budget and selector robustness.",
    "desktop-automation": "{name} ({owner}) — action plan, window/selector map and risk check before input.",
    "test-automation": "{name} ({owner}) — test plan, property/mutation plan and fixture budget.",
    "notification": "{name} ({owner}) — channel plan, dedup rules, escalation ladder and quiet hours.",
    "email-server": "{name} ({owner}) — mail flow plan, SPF/DKIM/DMARC check and mailbox budget.",
    "game-engine": "{name} ({owner}) — engine plan, frame/profile budget and asset pipeline check.",
    "robotics-middleware": "{name} ({owner}) — ROS graph plan, QoS profile, TF tree check and launch plan.",
    "iot-home": "{name} ({owner}) — device plan, protocol check and event budget.",
    "rtc-media": "{name} ({owner}) — SFU plan, codec matrix and bandwidth budget.",
    "video-editing": "{name} ({owner}) — edit/timeline plan and render budget.",
    "photo-management": "{name} ({owner}) — library plan, metadata schema and dedup policy.",
    "game-library": "{name} ({owner}) — library scan plan, metadata match and backup policy.",
    "mobile-framework": "{name} ({owner}) — app plan, platform check and build budget.",
    "network-privacy": "{name} ({owner}) — privacy network plan, DNS privacy check and resolver budget.",
    "vpn-tunnel": "{name} ({owner}) — tunnel plan, key/route check and throughput budget.",
    "ui-framework": "{name} ({owner}) — component plan, layout check and render budget.",
    "accounting": "{name} ({owner}) — ledger balance, invoice plan and reconciliation.",
    "task-queue": "{name} ({owner}) — queue plan, worker sizing and retry policy.",
    "dns-proxy": "{name} ({owner}) — resolver/proxy plan, blocklist check and query budget.",
}

NAME_OVERRIDE = {
    "huggingface/text-embeddings-inference": "text-embeddings-inference",
    "modelcontextprotocol/servers": "mcp-servers",
    "BerriAI/litellm": "litellm",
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
        summary = stem.format(name=display(row["slug"]), owner=owner)
        specs[row["num"]] = (domain, summary)

    print(f"rows: {len(ub.rows())} | resolved: {len(ub.repo_rows())} | specs: {len(specs)}")
    if unknown:
        print("MISSING STEM for domains:", sorted(set(unknown)))
        return 2
    if args.check:
        print("check only: nothing written")
        return 0

    lines = [
        '"""Curated specs for Hassan\'s eighth list (650 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650c.txt` via `brain.user_batch_650c`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650c"',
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
