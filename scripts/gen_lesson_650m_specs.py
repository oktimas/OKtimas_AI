#!/usr/bin/env python3
"""Generate curated specs for Hassan's thirteenth list (#1-#650, 2026-12-16).

Every row that resolves to a verified repo gets `(domain, summary)`.  The domain
comes from `brain.user_batch_650m` (section ranges + explicit overrides), the
summary from a per-domain stem that says what the native ops actually deliver —
never a fake claim.  Rows with no verifiable upstream repo get no spec.

Run:
    python scripts/gen_lesson_650m_specs.py            # write the module
    python scripts/gen_lesson_650m_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650m as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650m_specs.py"

STEMS = {
    "python-packaging": "{name} ({owner}) — lock/workspace plan, resolution check and install-time budget.",
    "code-quality": "{name} ({owner}) — lint/type-check plan, rule-coverage check and CI-minute budget.",
    "vcs-release": "{name} ({owner}) — release plan, changelog/version check and publish budget.",
    "profiling": "{name} ({owner}) — profiling session plan, hotspot check and overhead budget.",
    "office-docs": "{name} ({owner}) — document plan, structure/reference check and export budget.",
    "spreadsheet": "{name} ({owner}) — sheet/dataframe plan, formula/format check and row-count budget.",
    "feature-engineering": "{name} ({owner}) — design-matrix plan, term/collinearity check and memory budget.",
    "statistics": "{name} ({owner}) — test plan, assumption check and sample-size budget.",
    "anomaly-detection": "{name} ({owner}) — detector plan, threshold/contamination check and scoring budget.",
    "recommender-systems": "{name} ({owner}) — recommender plan, leakage/cold-start check and serving budget.",
    "frontend-framework": "{name} ({owner}) — app/state plan, bundle+dependency check and render budget.",
    "messaging": "{name} ({owner}) — channel plan, delivery/ordering check and throughput budget.",
    "notification": "{name} ({owner}) — notification plan, template/transport check and send-volume budget.",
    "image": "{name} ({owner}) — image pipeline plan, format/colour check and encode budget.",
    "ui-components": "{name} ({owner}) — component plan, upload/validation check and asset budget.",
    "rich-text-editor": "{name} ({owner}) — document-model plan, schema/command check and payload budget.",
    "scheduling": "{name} ({owner}) — calendar plan, timezone/availability check and slot budget.",
    "datetime": "{name} ({owner}) — date pipeline plan, timezone/DST check and format matrix.",
    "js-toolchain": "{name} ({owner}) — toolchain plan, mock/coverage check and run budget.",
    "go-ecosystem": "{name} ({owner}) — service plan, module/interface check and goroutine/memory budget.",
    "rust-ecosystem": "{name} ({owner}) — crate plan, feature/unsafe check and build/binary budget.",
    "jvm-ecosystem": "{name} ({owner}) — JVM plan, dependency/BOM check and heap/GC budget.",
    "mobile-framework": "{name} ({owner}) — app plan, platform/API check and build-size budget.",
    "web-framework-ruby-php": "{name} ({owner}) — app plan, routing/auth check and request budget.",
    "terminal-shell": "{name} ({owner}) — session plan, config/keybinding check and render budget.",
    "config-cli": "{name} ({owner}) — CLI/workflow plan, flag/config check and invocation budget.",
    "kubernetes": "{name} ({owner}) — workload plan, manifest/policy check and cluster resource budget.",
    "container-build": "{name} ({owner}) — image plan, layer/runtime check and disk/startup budget.",
    "cicd-pipeline": "{name} ({owner}) — pipeline plan, job/secret check and runner-minute budget.",
    "analytics": "{name} ({owner}) — event plan, schema/PII check and event-volume budget.",
    "database": "{name} ({owner}) — schema/ops plan, index/backup check and storage budget.",
    "vector-search": "{name} ({owner}) — index plan, dimension/metric check and recall/latency budget.",
    "data-platform": "{name} ({owner}) — pipeline plan, schema/partition check and scan budget.",
    "observability": "{name} ({owner}) — telemetry plan, SLO/attribute check and ingest budget.",
    "network-ops": "{name} ({owner}) — capture/probe plan, protocol check and packet/throughput budget.",
    "web-pentest": "{name} ({owner}) — engagement plan, scope/rule-of-engagement check and request budget.",
    "osint": "{name} ({owner}) — recon plan, source/verification check and query budget.",
    "payments-ledger": "{name} ({owner}) — payment flow plan, idempotency/reconciliation check and fee budget.",
    "fintech": "{name} ({owner}) — money-movement plan, currency/rounding check and settlement budget.",
    "erp-suite": "{name} ({owner}) — module plan, chart-of-accounts/workflow check and data budget.",
    "crm-helpdesk": "{name} ({owner}) — pipeline plan, SLA/field check and seat/message budget.",
    "e-commerce": "{name} ({owner}) — catalogue plan, checkout/stock check and order budget.",
    "email-marketing": "{name} ({owner}) — campaign plan, consent/deliverability check and send budget.",
    "workflow-orchestration": "{name} ({owner}) — workflow plan, trigger/idempotency check and run budget.",
    "rule-engine": "{name} ({owner}) — process plan, decision-table check and execution budget.",
    "test-automation": "{name} ({owner}) — test plan, fixture/assertion check and run-time budget.",
    "baas-cms": "{name} ({owner}) — data model plan, policy/permission check and storage budget.",
    "iot-home": "{name} ({owner}) — device plan, entity/state check and message budget.",
    "embedded-firmware": "{name} ({owner}) — board/firmware plan, image check and flash/RAM budget.",
    "media-libs": "{name} ({owner}) — media pipeline plan, codec/container check and transcode budget.",
    "photo-management": "{name} ({owner}) — library plan, metadata/dedup check and storage budget.",
    "game-library": "{name} ({owner}) — library/server plan, save/compat check and storage budget.",
    "rtc-media": "{name} ({owner}) — stream plan, codec/latency check and bandwidth budget.",
    "learning-corpus": "{name} ({owner}) — index plan, link/licence check and topic-coverage matrix.",
}

NAME_OVERRIDE = {
    "kotlinx.coroutines": "kotlinx-coroutines",
    "kotlinx.serialization": "kotlinx-serialization",
    "editor.js": "editor-js",
    "socket.io": "socket-io",
    "socket.io-client": "socket-io-client",
    "uWebSockets.js": "uWebSockets-js",
    "pdfminer.six": "pdfminer-six",
    "Handlebars-rust": "handlebars-rust",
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
        '"""Curated specs for Hassan\'s thirteenth list (650 rows, 2026-12-16) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650m.txt` via `brain.user_batch_650m`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650m"',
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
