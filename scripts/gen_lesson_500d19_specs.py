"""Generate `brain/lesson_500d19_specs.py` — curated domain + summary per row.

Domain comes from the numbered sections of the list
(`brain.user_batch_500d19.SECTION_RANGES`); the summary states exactly what the
native ops deliver.  Regenerate with:

    python scripts/gen_lesson_500d19_specs.py [--check]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_500d19 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_500d19_specs.py"

DOMAIN_PURPOSE = {
    "agent-sdk": "SDK/UI integration planning over the public agent API",
    "multi-agent": "multi-agent topology, tool and handoff planning",
    "mcp-server": "MCP server scoping, tool catalogue and transport planning",
    "rag-graph": "retrieval/RAG pipeline plans, index checks and query budgets",
    "benchmark": "evaluation plans, harness checks and scoring budgets",
    "security-ops": "guardrail, injection and safety-policy checks",
    "inference-serving": "local/remote model serving plans, kernel checks and load budgets",
    "datasets": "labelling/dataset plans, schema checks and throughput budgets",
    "voice-stack": "voice pipeline plans, latency budgets and audio precondition checks",
    "autonomy-stack": "browser/OS automation plans, action checks and run budgets",
    "test-automation": "test plans, fixtures and automation checks",
    "workflow-orchestration": "workflow/DAG plans, trigger checks and delivery budgets",
    "analytics": "analytics plans, metric checks and warehouse budgets",
    "dataviz": "visualisation plans, chart/data checks and render budgets",
    "self-hosting": "deployment plans, service checks and rollback budgets",
    "observability": "telemetry plans, SLO checks and ingest budgets",
    "backup-storage": "backup/retention plans, integrity checks and capacity budgets",
    "accounting": "ledger/invoice plans, reconciliation checks and tax budgets",
    "e-commerce": "storefront plans, catalog checks and order budgets",
    "crm-helpdesk": "CRM/helpdesk plans, pipeline checks and workload budgets",
    "scheduling": "booking/scheduling plans, availability checks and capacity budgets",
    "clinical-informatics": "clinical data plans, FHIR conformance checks and interface budgets",
    "lms-platform": "course/roster plans, LTI checks and grading policies",
    "learning-science": "learning-platform plans, content checks and progress budgets",
    "vision-models": "generative-media plans, model checks and render budgets",
    "video": "video pipeline plans, codec checks and render budgets",
    "web-3d": "3D scene-graph plans, asset checks and render budgets",
    "robotics-middleware": "robotics stack plans, interface checks and rate budgets",
    "iot-home": "smart-home deployment plans, automation checks and message budgets",
    "browser-automation": "browser run plans, selector checks and run budgets",
    "computer-use": "computer-use task plans, GUI action checks and screen-vision budgets",
    "agent-harness": "coding-agent harness plans, context budgets and patch plans",
    "sandbox-runtime": "sandbox isolation plans, egress checks and execution budgets",
    "document-ai": "document parsing/layout/OCR plans and extraction budgets",
    "pdf-tooling": "PDF structure plans, checks and render budgets",
    "email-server": "mail server plans, auth checks and capacity budgets",
    "general": "native planning, validation and estimation over the public contract",
    "time-series": "forecast plans, motif scans and backtest statistics",
    "agent-economy": "agent wallet policies, payment rails and spend limits",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def _display(name: str) -> str:
    if name and name[0].islower() and name == name.lower():
        return name[0].upper() + name[1:]
    return name


def render() -> str:
    rows = ub.repo_rows()
    lines = [
        '"""Curated specs for Hassan\'s sixth list (500d19 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_500d19.txt` via `brain.user_batch_500d19`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "500d19"',
        "COUNT = %d" % len(rows),
        "",
        "SPECS = {",
    ]
    for row in rows:
        name = _display(row["name"])
        owner = row["slug"].split("/", 1)[0]
        lines.append("    %d: (%r, %r)," % (row["num"], row["domain"],
                                           "%s (%s) — %s." % (name, owner, _purpose(row["domain"]))))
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
        "    from brain import user_batch_500d19 as ub",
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
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("lesson-500d19 specs up to date (%d rows)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("lesson-500d19 specs STALE (%d rows)" % len(ub.repo_rows()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
