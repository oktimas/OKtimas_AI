"""Generate `brain/lesson_948_specs.py` — curated domain + summary per row.

Curation is deterministic and auditable: the domain comes from the numbered
section of Hassan's list (`brain.user_batch_948.SECTION_RANGES`) and the summary
states exactly what OKTIMAS does natively with that repo.  No capability is
invented; every domain maps to the shared engines in
`brain/empire_impl_lesson_948.py`.

    python scripts/gen_lesson_948_specs.py --check
    python scripts/gen_lesson_948_specs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_948 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_948_specs.py"

# domain -> what the native ops actually deliver for that kind of repo
DOMAIN_PURPOSE = {
    "game-engine": "engine selection, capability profile and asset-pipeline planning for games and simulations",
    "3d-cad": "mesh repair/decimation planning, CAD format validation and export planning",
    "photo-management": "photo ingest/develop/archive planning, metadata field maps and library sizing",
    "video-editing": "edit pipeline planning, render time/size budgets and timeline integrity checks",
    "daw-audio": "session routing plans, latency budgets and plugin compatibility checks",
    "music-notation": "score production plans, notation validity checks and export-format matrices",
    "music-programming": "synthesis/DSP graph plans, CPU budgets and patch validation",
    "live-coding": "live-set planning, pattern syntax checks and performance budgets",
    "midi-music": "MIDI port/clock plans, stream checks and backend matrices",
    "audio-analysis": "analysis pipelines, feature catalogues and compute budgets",
    "voice-stack": "voice assistant, TTS and ASR planning with memory",
    "asr-speech": "ASR engine plans, accuracy/throughput budgets and audio precondition checks",
    "rtc-media": "realtime media topology plans, SFU capacity budgets and codec matrices",
    "quic-transport": "QUIC/WebTransport plans, congestion checks and throughput budgets",
    "web-media-standards": "web capture/encode/transport plans, compatibility checks and feature matrices",
    "codec": "encode/mux plans, quality-vs-size budgets and codec/container matrices",
    "quantum-computing": "circuit plans, qubit/depth budgets and backend matrices",
    "quantum-manybody": "many-body calculation plans, bond-dimension budgets and model checks",
    "quantum-chemistry": "run plans, basis-set checks and SCF cost budgets",
    "materials-md": "MD run plans, system sanity checks and compute budgets",
    "math-symbolic": "symbolic solving, unit checks and precision planning",
    "notebook": "notebook workflow plans, kernel checks and reproducibility audits",
    "statistics": "analysis plans, assumption checks and power/sample-size budgets",
    "optimization": "optimisation space design, LP plans and Pareto budgets",
    "simulation": "ABM/queue/ODE simulation specifications and experiments",
    "automotive-can": "CAN integration plans, DBC validation and bus-load budgets",
    "power-grid": "power-system study plans, power-flow checks and simulation budgets",
    "industrial-scada": "SCADA/OT integration plans, point maps and protocol checks",
    "adtech": "auction/consent plans, bid budgets and privacy checks",
    "cdn": "edge deployment plans, cache/egress budgets and TLS checks",
    "dns-server": "DNS deployment plans, zone validation and capacity budgets",
    "email-server": "mail-server plans, SPF/DKIM/DMARC checks and capacity budgets",
    "trading-infra": "FIX session plans, message checks and latency budgets",
    "quant-finance": "portfolio optimisation, risk metrics and backtest statistics",
    "lms-platform": "course/roster plans, LTI checks and gradebook policy",
    "legaltech": "document workflow plans, citation checks and legal document schemas",
    "proptech": "property data plans, listing completeness checks and valuation budgets",
    "test-automation": "test plans, property/mutation plans and fixtures",
    "docs-tooling": "docs site plans, build checks and toolchain matrices",
    "i18n": "localisation plans, locale bundle checks and format matrices",
    "datetime": "date/time handling plans, timezone checks and duration budgets",
    "task-queue": "queue topology plans, configuration checks and backlog budgets",
    "kubernetes": "cluster/workload plans, manifest checks and capacity budgets",
    "mlops-platform": "serving plans, rollout readiness checks and cost/latency budgets",
    "storage-virtualization": "storage/cluster plans, filesystem checks and capacity budgets",
    "observability": "check plans, SLOs and status pages",
    "database": "deployment plans, schema checks and capacity budgets",
    "graphql-api": "schema checks, resolver plans and query-cost budgets",
    "web-framework": "service plans, route/API checks and capacity budgets",
    "js-toolchain": "build plans, bundle-size budgets and config checks",
    "data-validation": "schema checks, coercion plans and quality rules",
    "general": "native planning, validation and estimation ops over the public contract",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def render() -> str:
    rows = ub.repo_rows()
    lines = [
        '"""Curated specs for Hassan\'s fifth list (948 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_948.txt` via `brain.user_batch_948`.",
        "Every row maps to one of the registered domains; the summary says exactly",
        "what the native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_948_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        "LIST_ID = \"948\"",
        "COUNT = %d" % len(rows),
        "",
        "SPECS = {",
    ]
    for row in rows:
        domain = row["domain"]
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
    lines.append("    from brain import user_batch_948 as ub")
    lines.append("")
    lines.append("    repo = ub.repo_rows()")
    lines.append("    nums = [r[\"num\"] for r in repo]")
    lines.append("    slugs = [r[\"slug_lower\"] for r in repo]")
    lines.append("    dups = sorted({s for s in slugs if slugs.count(s) > 1})")
    lines.append("    return {")
    lines.append("        \"list\": LIST_ID,")
    lines.append("        \"expected\": len(repo),")
    lines.append("        \"curated\": len(SPECS),")
    lines.append("        \"missing_numbers\": [n for n in nums if n not in SPECS],")
    lines.append("        \"out_of_range\": [n for n in SPECS if n not in nums],")
    lines.append("        \"duplicate_slugs\": len(dups),")
    lines.append("        \"domains\": len({d for d, _ in SPECS.values()}),")
    lines.append("    }")
    lines.append("")
    lines.append("")
    lines.append("__all__ = [\"SPECS\", \"EXTRA_OPS\", \"COUNT\", \"LIST_ID\",")
    lines.append("           \"covered_user_numbers\", \"status\"]")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("lesson-948 specs up to date (%d rows)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("lesson-948 specs STALE (%d rows)" % len(ub.repo_rows()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
