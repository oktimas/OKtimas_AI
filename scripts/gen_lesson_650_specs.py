"""Generate `brain/lesson_650_specs.py` — curated domain + summary per row.

Curation is deterministic and auditable: the domain comes from the numbered
section of Hassan's list (`brain.user_batch_650.SECTION_RANGES`) and the summary
states exactly what OKTIMAS does natively with that repo.  No capability is
invented; every domain maps to the shared engines in
`brain/empire_impl_lesson_650.py` or to an already-registered domain of an
earlier batch (optimization, js-toolchain, game-engine, music-programming,
daw-audio, math-symbolic, data-platform, diagramming).

    python scripts/gen_lesson_650_specs.py --check
    python scripts/gen_lesson_650_specs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650 as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650_specs.py"

# domain -> what the native ops actually deliver for that kind of repo
DOMAIN_PURPOSE = {
    "optimization": "solver/mip planning, LP-vs-CP selection, Pareto budgets and constraint checks",
    "rust-ecosystem": "crate integration plans, Cargo feature checks and build time/size budgets",
    "go-ecosystem": "module integration plans, service config checks and binary footprint budgets",
    "js-toolchain": "build plans, bundle-size budgets and config checks for the JS toolchain",
    "secrets-privacy": "vault deployment plans, credential policy checks and rotation budgets",
    "social-frontends": "alternative-frontend plans, feed compatibility checks and instance budgets",
    "vpn-tunnel": "tunnel/VPN deployment plans, peer-config checks and throughput budgets",
    "network-privacy": "overlay/privacy-network plans, resolver checks and capacity budgets",
    "game-engine": "engine selection, capability profile and asset-pipeline planning",
    "music-programming": "synthesis/DSP graph plans, CPU budgets and patch validation",
    "daw-audio": "session routing plans, latency budgets and plugin compatibility checks",
    "ui-components": "design-system adoption plans, token/a11y checks and bundle budgets",
    "math-symbolic": "symbolic solving, unit checks and precision planning",
    "astro-science": "scientific pipeline plans, run-config checks and compute budgets",
    "data-viz": "visualisation plans, chart-spec checks and render budgets",
    "diagramming": "diagram plans, syntax checks and node/edge budgets",
    "fintech": "money-flow integration plans, ledger/payment checks and settlement budgets",
    "travel-sports": "trip/event plans, open-dataset checks and itinerary budgets",
    "translation-speech": "speech/translation pipeline plans, model quality checks and compute budgets",
    "civic-tech": "participation platform plans, integrity checks and community capacity budgets",
    "data-platform": "platform plans, table/config checks and capacity budgets",
    "general": "native planning, validation and estimation ops over the public contract",
}


def _purpose(domain: str) -> str:
    return DOMAIN_PURPOSE.get(domain, DOMAIN_PURPOSE["general"])


def render() -> str:
    rows = ub.repo_rows()
    lines = [
        '"""Curated specs for Hassan\'s seventh list (650 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650.txt` via `brain.user_batch_650`.",
        "Every row maps to one of the registered domains; the summary says exactly",
        "what the native ops deliver.  Regenerate with",
        "`python scripts/gen_lesson_650_specs.py`.",
        "",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        "LIST_ID = \"650\"",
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
    def covered():
        return sorted(SPECS)

    lines.append("def covered_user_numbers() -> list:")
    lines.append("    return sorted(SPECS)")
    lines.append("")
    lines.append("")
    lines.append("def status() -> dict:")
    lines.append("    from brain import user_batch_650 as ub")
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
        print("lesson-650 specs up to date (%d rows)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("lesson-650 specs STALE (%d rows)" % len(ub.repo_rows()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d rows)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
