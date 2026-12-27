#!/usr/bin/env python3
"""Generate curated specs for Hassan's ninth list (#1-#650, 2026-12-10).

Every row that resolves to a verified repo gets `(domain, summary)`.  The domain
comes from `brain.user_batch_650d` (section ranges + explicit overrides), the
summary from a per-domain stem that says what the native ops actually deliver —
never a fake claim.  Rows with no verifiable upstream repo get no spec.

Run:
    python scripts/gen_lesson_650d_specs.py            # write the module
    python scripts/gen_lesson_650d_specs.py --check    # report only
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

OUT = ROOT / "brain" / "lesson_650d_specs.py"

STEMS = {
    "cicd-pipeline": "{name} ({owner}) — workflow plan, job/step graph check and runner-minute budget.",
    "editor-ide": "{name} ({owner}) — extension/config plan, capability check and startup/resource budget.",
    "mobile-framework": "{name} ({owner}) — app plan, platform check and build/asset budget.",
    "desktop-app": "{name} ({owner}) — client plan, packaging/protocol check and install budget.",
    "notes": "{name} ({owner}) — vault/notes plan, link integrity check and sync budget.",
    "diagramming": "{name} ({owner}) — diagram plan, shape/connector check and export budget.",
    "3d-cad": "{name} ({owner}) — scene/addon plan, geometry check and render budget.",
    "image": "{name} ({owner}) — image pipeline plan, format/colour check and export budget.",
    "daw-audio": "{name} ({owner}) — session plan, plugin/latency check and render budget.",
    "music-library": "{name} ({owner}) — library plan, metadata check and storage budget.",
    "music-programming": "{name} ({owner}) — patch/module plan, voice check and CPU budget.",
    "live-coding": "{name} ({owner}) — set plan, pattern/sample check and tempo budget.",
    "web-animation": "{name} ({owner}) — sketch plan, canvas/perf check and frame budget.",
    "media-libs": "{name} ({owner}) — app plan, library/platform check and build budget.",
    "game-engine": "{name} ({owner}) — engine plan, scene/asset check and frame/profile budget.",
    "web-3d": "{name} ({owner}) — scene plan, loader/material check and draw-call budget.",
    "simulation": "{name} ({owner}) — runtime plan, tracking/pose check and latency budget.",
    "iot-home": "{name} ({owner}) — device/integration plan, entity check and event budget.",
    "home-automation": "{name} ({owner}) — automation plan, device mapping check and message budget.",
    "embedded-firmware": "{name} ({owner}) — board/firmware plan, image check and flash/RAM budget.",
    "self-hosting": "{name} ({owner}) — service plan, port/volume check and resource budget.",
    "dashboard-app": "{name} ({owner}) — dashboard plan, widget/service check and refresh budget.",
    "iac-terraform": "{name} ({owner}) — module plan, plan-diff check and apply cost/time budget.",
    "kubernetes": "{name} ({owner}) — manifest/chart plan, policy check and cluster resource budget.",
    "supply-chain": "{name} ({owner}) — attestation plan, signature/provenance check and verify budget.",
    "observability": "{name} ({owner}) — telemetry plan, SLO/alert check and ingest budget.",
    "security-ops": "{name} ({owner}) — control plan, coverage check and test/exploit budget.",
    "dfir-forensics": "{name} ({owner}) — collection plan, artefact/timeline check and storage budget.",
    "malware-analysis": "{name} ({owner}) — triage plan, sample/hash check and sandbox budget.",
    "runtime-security": "{name} ({owner}) — runtime policy plan, rule check and event budget.",
    "e-commerce": "{name} ({owner}) — store plan, catalog/checkout check and order budget.",
    "baas-cms": "{name} ({owner}) — content model plan, permission check and storage budget.",
    "docs-tooling": "{name} ({owner}) — docs site plan, link/build check and page matrix.",
    "api-spec": "{name} ({owner}) — spec plan, lint/contract check and mock/example matrix.",
    "test-automation": "{name} ({owner}) — test plan, collection check and run budget.",
}

NAME_OVERRIDE = {
    "actions/starter-workflows": "starter-workflows",
    "microsoft/vscode-python": "vscode-python",
    "seagle0128/.emacs.d": "emacs-config",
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
        '"""Curated specs for Hassan\'s ninth list (650 rows, 2026-12-10) — generated.',
        "",
        "Source: `brain/data/empire_user_list_650d.txt` via `brain.user_batch_650d`.",
        "SPECS[num] = (domain, summary)",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650d"',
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
