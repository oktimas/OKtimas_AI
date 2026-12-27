#!/usr/bin/env python3
"""Generate curated specs for Hassan's 650n list (#1-#500, 2026-12-19).

Every row that resolves to a verified repo gets `(domain, summary)`.  The domain
comes from `brain.user_batch_650n` (block defaults + explicit overrides), the
summary from a per-domain stem that says what the native ops actually deliver —
never a fake claim.  Rows with no verifiable upstream repo get no spec.

Run:
    python scripts/gen_lesson_650n_specs.py            # write the module
    python scripts/gen_lesson_650n_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650n as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650n_specs.py"

STEMS = {
    "3d-cad": "{name} ({owner}) — scene/addon plan, geometry check and render budget.",
    "agent-harness": "{name} ({owner}) — agent loop plan, tool/guardrail check and step/token budget.",
    "agent-sdk": "{name} ({owner}) — agent SDK plan, capability check and runtime resource budget.",
    "agent-skills": "{name} ({owner}) — skill package plan, SKILL.md trigger check and context budget.",
    "agent-workflow": "{name} ({owner}) — workflow plan, step/state check and run budget.",
    "analytics": "{name} ({owner}) — event/device plan, schema check and event-volume budget.",
    "asr-speech": "{name} ({owner}) — transcription plan, audio/language check and compute budget.",
    "audio": "{name} ({owner}) — audio pipeline plan, format check and render/stream budget.",
    "benchmark": "{name} ({owner}) — eval plan, task/grader check and run-count budget.",
    "bi-analytics": "{name} ({owner}) — dashboard plan, metric/join check and refresh budget.",
    "bioinformatics": "{name} ({owner}) — sequence/data plan, format check and compute budget.",
    "blockchain-defi": "{name} ({owner}) — on-chain plan, contract/tx check and gas budget.",
    "browser-automation": "{name} ({owner}) — browser flow plan, selector/permission check and step budget.",
    "chain-node": "{name} ({owner}) — node plan, consensus/config check and resource budget.",
    "cicd-pipeline": "{name} ({owner}) — pipeline plan, job/secret check and runner-minute budget.",
    "code-intel": "{name} ({owner}) — code-index plan, symbol/graph check and indexing budget.",
    "code-quality": "{name} ({owner}) — lint/type plan, rule coverage check and CI budget.",
    "computer-use": "{name} ({owner}) — GUI action plan, screen/element check and step budget.",
    "container-build": "{name} ({owner}) — image plan, layer/runtime check and disk budget.",
    "crm-helpdesk": "{name} ({owner}) — pipeline plan, SLA/field check and seat/message budget.",
    "data-platform": "{name} ({owner}) — pipeline plan, schema/partition check and scan budget.",
    "database": "{name} ({owner}) — schema/ops plan, index/backup check and storage budget.",
    "design-system": "{name} ({owner}) — component/token plan, accessibility check and bundle budget.",
    "desktop-app": "{name} ({owner}) — client plan, packaging/protocol check and install budget.",
    "desktop-automation": "{name} ({owner}) — automation plan, permission/selector check and step budget.",
    "dev-toolchain": "{name} ({owner}) — toolchain plan, config/integration check and run budget.",
    "diagramming": "{name} ({owner}) — diagram plan, shape/connector check and export budget.",
    "docs-tooling": "{name} ({owner}) — docs site plan, link/build check and page matrix.",
    "document-ai": "{name} ({owner}) — extraction plan, schema/field check and page budget.",
    "editor-ide": "{name} ({owner}) — extension plan, capability check and startup budget.",
    "email-server": "{name} ({owner}) — mail plan, DNS/auth check and send-volume budget.",
    "embedded-firmware": "{name} ({owner}) — board/firmware plan, image check and flash/RAM budget.",
    "erp-suite": "{name} ({owner}) — module plan, accounting/workflow check and data budget.",
    "formal-methods": "{name} ({owner}) — specification plan, property/proof check and verifier budget.",
    "frontend-framework": "{name} ({owner}) — app plan, bundle/dependency check and render budget.",
    "game-engine": "{name} ({owner}) — engine plan, scene/asset check and frame/profile budget.",
    "general": "{name} ({owner}) — capability plan, requirement check and resource budget.",
    "graph-database": "{name} ({owner}) — graph model plan, traversal/index check and query budget.",
    "image": "{name} ({owner}) — image pipeline plan, format/colour check and export budget.",
    "inference-serving": "{name} ({owner}) — serving plan, model/runtime check and latency/memory budget.",
    "jvm-ecosystem": "{name} ({owner}) — JVM plan, dependency/BOM check and heap/GC budget.",
    "knowledge-ontology": "{name} ({owner}) — ontology plan, class/relation check and reasoner budget.",
    "learning-corpus": "{name} ({owner}) — index plan, link/licence check and topic-coverage matrix.",
    "legaltech": "{name} ({owner}) — legal corpus plan, citation/jurisdiction check and review budget.",
    "long-context": "{name} ({owner}) — context plan, chunk/budget check and token matrix.",
    "malware-analysis": "{name} ({owner}) — triage plan, sample/hash check and sandbox budget.",
    "math-symbolic": "{name} ({owner}) — expression plan, axiom/step check and compute budget.",
    "mcp-host": "{name} ({owner}) — MCP hub plan, server/tool check and connection budget.",
    "mcp-server": "{name} ({owner}) — MCP server plan, tool schema check and call budget.",
    "memory": "{name} ({owner}) — memory plan, write/recall check and storage budget.",
    "messaging": "{name} ({owner}) — channel plan, delivery/ordering check and throughput budget.",
    "ml-framework": "{name} ({owner}) — training plan, config/dataset check and compute budget.",
    "mobile-framework": "{name} ({owner}) — app plan, platform/API check and build-size budget.",
    "model-family": "{name} ({owner}) — model plan, config/capability check and serving budget.",
    "multi-agent": "{name} ({owner}) — team plan, role/handoff check and token/step budget.",
    "network-ops": "{name} ({owner}) — network plan, topology/protocol check and bandwidth budget.",
    "notebook": "{name} ({owner}) — notebook plan, kernel/cell check and runtime budget.",
    "notes": "{name} ({owner}) — vault/notes plan, link integrity check and sync budget.",
    "observability": "{name} ({owner}) — telemetry plan, SLO/attribute check and ingest budget.",
    "office-docs": "{name} ({owner}) — document plan, structure/reference check and export budget.",
    "planning": "{name} ({owner}) — plan, dependency/step check and horizon budget.",
    "prompt-optimization": "{name} ({owner}) — prompt plan, variable/guardrail check and token matrix.",
    "quant-finance": "{name} ({owner}) — strategy/data plan, lookahead/risk check and compute budget.",
    "rag-graph": "{name} ({owner}) — retrieval plan, chunk/graph check and query budget.",
    "reasoning": "{name} ({owner}) — reasoning plan, step/evidence check and token budget.",
    "rl-environment": "{name} ({owner}) — environment plan, reset/step check and rollout budget.",
    "rl-library": "{name} ({owner}) — RL library plan, algorithm/config check and training budget.",
    "robotics-middleware": "{name} ({owner}) — robot stack plan, topic/QoS check and latency budget.",
    "sandbox-runtime": "{name} ({owner}) — sandbox plan, isolation/policy check and resource budget.",
    "scaffolding": "{name} ({owner}) — project scaffold plan, template/layout check and file matrix.",
    "scholarly-publishing": "{name} ({owner}) — manuscript plan, citation/reference check and submission budget.",
    "secrets-crypto": "{name} ({owner}) — key/secret plan, algorithm/storage check and rotation budget.",
    "secrets-privacy": "{name} ({owner}) — privacy plan, redaction/retention check and audit budget.",
    "security-ops": "{name} ({owner}) — control plan, coverage check and scan/test budget.",
    "self-hosting": "{name} ({owner}) — service plan, port/volume check and resource budget.",
    "self-improvement": "{name} ({owner}) — evolution plan, mutation/fitness check and evaluation budget.",
    "social-capture": "{name} ({owner}) — capture plan, endpoint/auth check and rate budget.",
    "storage-virtualization": "{name} ({owner}) — storage plan, layer/snapshot check and capacity budget.",
    "synthetic-data": "{name} ({owner}) — generation plan, schema/quality check and sample budget.",
    "talking-head": "{name} ({owner}) — avatar plan, audio/lip-sync check and render budget.",
    "terminal-shell": "{name} ({owner}) — session plan, config/keybinding check and render budget.",
    "test-automation": "{name} ({owner}) — test plan, fixture/assertion check and run-time budget.",
    "trading-infra": "{name} ({owner}) — trading plan, order/risk check and latency budget.",
    "translation-speech": "{name} ({owner}) — translation plan, language/quality check and token budget.",
    "ui-components": "{name} ({owner}) — component plan, prop/a11y check and bundle budget.",
    "ui-visual": "{name} ({owner}) — visual asset plan, colour/format check and size budget.",
    "vector-search": "{name} ({owner}) — index plan, dimension/metric check and recall/latency budget.",
    "video": "{name} ({owner}) — video pipeline plan, codec/container check and render budget.",
    "video-editing": "{name} ({owner}) — edit plan, timeline/media check and render budget.",
    "vision-models": "{name} ({owner}) — vision plan, input/resolution check and inference budget.",
    "vision-toolkit": "{name} ({owner}) — vision toolkit plan, model/format check and inference budget.",
    "voice-stack": "{name} ({owner}) — voice pipeline plan, model/latency check and audio budget.",
    "web-animation": "{name} ({owner}) — animation plan, timeline/perf check and frame budget.",
    "web-browser": "{name} ({owner}) — browser plan, tab/session check and memory budget.",
    "web-extract": "{name} ({owner}) — extraction plan, selector/schema check and request budget.",
    "web-framework": "{name} ({owner}) — app plan, route/template check and request budget.",
    "web-framework-python": "{name} ({owner}) — app plan, route/dependency check and worker budget.",
    "web-framework-ruby-php": "{name} ({owner}) — app plan, route/migration check and request budget.",
    "web-pentest": "{name} ({owner}) — engagement plan, scope/rule-of-engagement check and request budget.",
    "workflow-orchestration": "{name} ({owner}) — workflow plan, trigger/idempotency check and run budget.",
}


def display(slug: str) -> str:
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
        '"""Curated specs for Hassan\'s 650n list (500 rows, 2026-12-19) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650n.txt` via `brain.user_batch_650n`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650n"',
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
