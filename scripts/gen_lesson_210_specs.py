#!/usr/bin/env python3
"""Generate `brain/lesson_210_specs.py` + `brain/programme_lesson_210.py`.

Hassan's tenth list (210 rows, 2026-12-16).  This batch is unusual on purpose:
192 of the 210 rows were already integrated by earlier lists, so only the rows
that GitHub verifies AND the manifest does not already own get a spec here.
Nothing is re-integrated, nothing is invented.

Inputs
    brain/data/empire_batch_210_status.json     verdict per row (live GitHub + manifest)
    brain/data/empire_batch_210_licenses.json   licence evidence per new row

Outputs
    brain/lesson_210_specs.py        SPECS[num] = (domain, summary)   — curated
    brain/programme_lesson_210.py    LESSON_SLUGS / COUNT / SHA256    — generated

    python scripts/gen_lesson_210_specs.py --check
    python scripts/gen_lesson_210_specs.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_210_status.json"
BRAIN = ROOT / "brain"
LIST_ID = "210"

# num -> (domain, summary).  Domains are the existing empire vocabulary — this
# batch adds NO domain and NO op, so zero algorithm code is duplicated.
CURATED: dict[int, tuple[str, str]] = {
    27: ("browser-automation",
         "midscene — AI UI automation for web/mobile pages: natural-language action "
         "chain, visual grounding and assertion snapshots instead of brittle selectors."),
    34: ("desktop-automation",
         "xdotool — X11 window/keyboard/mouse automation CLI: action plan, window map "
         "and selector strategy for Linux desktops (also the backend many GUI agents use)."),
    36: ("sandbox-runtime",
         "e2b desktop — sandboxed virtual desktop for computer-use agents: sandbox plan, "
         "isolation check and exec/mount/egress policy for untrusted GUI work."),
    37: ("computer-use",
         "OpenAdapt — GUI process automation learned from screen recordings: computer "
         "plan, action check and vision budget over real desktop sessions."),
    38: ("computer-use",
         "MobileAgent — multimodal phone GUI agent: screenshot perception, tap/type "
         "action check and vision budget for Android/iOS apps."),
    39: ("computer-use",
         "AppAgent — LLM multimodal agent that operates smartphone apps through the "
         "accessibility tree and screenshots: plan, action check, vision budget."),
    40: ("computer-use",
         "droidrun (mobilerun) — Android device automation agents over ADB: computer "
         "plan, action check and vision budget across apps."),
    41: ("benchmark",
         "android_world — 116-task Android agent benchmark: deterministic grading, "
         "report roll-up, needle retrieval and score normalization."),
    46: ("mcp-server",
         "awesome-mcp-servers (appcypher, archived) — curated MCP server catalogue: tool "
         "surface review, risk review and argument plan. Upstream states no licence, so "
         "this row is attribution-only: no upstream text or code is copied."),
    79: ("markdown-render",
         "marp — markdown-to-slide-deck toolchain: render plan, AST audit and safety "
         "check for decks that must look identical everywhere."),
    88: ("audio",
         "audiocraft — MusicGen / AudioGen music and sound generation: audio features, "
         "stem plan and TTS/ASR plan for generated audio assets."),
    91: ("ui-visual",
         "screenshot-to-code — screenshot/design-to-code generation: visual plan, "
         "snapshot policy and visual diff check for UI reproductions."),
    105: ("i18n",
         "LibreTranslate — self-hosted machine translation API: l10n plan, locale check "
         "and locale matrix. AGPL-3.0: attribution only, upstream code is never copied."),
    106: ("i18n",
         "argos-translate — offline neural translation (OpenNMT stack): l10n plan, "
         "locale check and locale matrix for no-network translation."),
    112: ("voice-stack",
         "vocode-core — real-time voice agent framework (telephony, STT/TTS streaming): "
         "ASR plan, TTS plan, wakeword plan and assistant latency plan."),
    124: ("e-invoicing-tax",
         "InvoiceShelf — self-hosted invoicing and expense app: invoice format, ID check, "
         "tax calc and FX convert. AGPL-3.0: attribution only, no upstream code copied."),
    136: ("data-profiling",
         "OpenRefine — data cleaning and wrangling workbench: table profiling, EDA report "
         "and outlier scan before any transform is trusted."),
    196: ("benchmark",
         "BrowserGym — web-agent gym and benchmark environment: deterministic grading, "
         "report roll-up, needle retrieval and score normalization."),
}

SPECS_TEMPLATE = '''"""Curated specs for Hassan's tenth list (210 rows, 2026-12-16) — generated.

Source: `brain/data/empire_user_list_210.txt` resolved against live GitHub in
`brain/data/empire_batch_210_status.json`.  192 of the 210 rows were integrated
by earlier lists and are never re-integrated; the {count} rows below are the ones
that are genuinely new.  SPECS[num] = (domain, summary).
"""
from __future__ import annotations

LIST_ID = "{list_id}"
COUNT = {count}

SPECS = {{
{body}
}}
'''

PROGRAMME_TEMPLATE = '''"""User list #210 — Hassan's tenth repo batch (2026-12-16), generated.

The full 210-row list, verified row by row against the live GitHub API and the
current manifest.  Every row keeps Hassan's original number; rows that an earlier
list already owned are listed here as well, but `programme_canon.canonical_slugs`
dedupes them, so nothing is ever integrated twice.

Source of truth: `brain/data/empire_user_list_210.txt` (exact order, never
renumbered).  Regenerate with `python scripts/gen_lesson_210_specs.py`.

Verdicts: {integrated} already integrated · {new} new (seeded by this batch) ·
{missing} with no verifiable upstream repo.
Slugs: {count} canonical (renames resolved as GitHub reports them)
SHA-256 of the joined list: {sha}
"""
from __future__ import annotations

LIST_ID = "{list_id}"
COUNT = {count}
SHA256 = "{sha}"

LESSON_SLUGS: tuple[str, ...] = (
{body}
)
'''


def rows() -> list[dict]:
    data = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    return list(data.get("rows") or [])


def render_specs() -> tuple[Path, str, int]:
    out = []
    for num in sorted(CURATED):
        domain, summary = CURATED[num]
        out.append("    %d: (%r, %r)," % (num, domain, summary))
    body = "\n".join(out)
    return (BRAIN / "lesson_210_specs.py",
            SPECS_TEMPLATE.format(list_id=LIST_ID, count=len(CURATED), body=body),
            len(CURATED))


def render_programme(all_rows: list[dict]) -> tuple[Path, str, int]:
    slugs: list[str] = []
    seen: set[str] = set()
    for r in all_rows:
        slug = str(r.get("canonical") or r.get("listed_as") or "")
        if not slug or slug.lower() in seen:
            continue
        seen.add(slug.lower())
        slugs.append(slug)
    sha = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    body = "\n".join("    %r," % s for s in slugs)
    counts = {v: sum(1 for r in all_rows if r.get("verdict") == v)
              for v in ("integrated", "new", "missing")}
    return (BRAIN / "programme_lesson_210.py",
            PROGRAMME_TEMPLATE.format(list_id=LIST_ID, count=len(slugs), sha=sha,
                                      body=body, **counts),
            len(slugs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    all_rows = rows()
    targets = [render_specs(), render_programme(all_rows)]
    stale = 0
    for path, text, count in targets:
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        state = "ok" if current == text else "stale"
        if state == "stale":
            stale += 1
            if not args.check:
                path.write_text(text, encoding="utf-8")
        print("%-40s %-5s rows=%d" % (path.name, state, count))
    if args.check and stale:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
