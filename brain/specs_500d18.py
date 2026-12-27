"""Curated specs — 500d18 list, batch 1 (rows 1-15; 11 verified-new).

Key = Hassan's original row number in
`brain/data/empire_user_list_500_2026-12-18.txt` (never renumbered).
Values = (display name, OKTIMAS domain, one-line summary, extra ops).

Licences come from `brain/data/_b1_500d18_audit.json` (live GitHub API,
2026-12-19): MIT except `NousResearch/hermes-agent` (NOASSERTION → unverified)
and `anthropics/skills` (row 11, already owned by an earlier list).
Nothing upstream is copied; each repo becomes a native adapter module.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

LIST_ID = "500d18"

#: Batches 1 and 2 are hand-curated below.  Later batches are appended by
#: `scripts/pipeline_500d18_batch.py` into this JSON file so this module never
#: has to be rewritten:
#:   {"<row num>": [name, domain, summary, [extra_ops]], ...}
_AUTO_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500d18_generated_specs.json"

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    1: ("REA", "agent-architecture",
        "Reverse-engineering agent toolkit: RE anything from app behaviour "
        "down to native binaries, built for Claude Code style agents.", []),
    2: ("Matt Pocock Skills", "agent-architecture",
        "Practical agent skills for real engineers, straight from Matt "
        "Pocock's .agents directory.", []),
    3: ("Superpowers", "agent-architecture",
        "Agentic skills framework and software-development methodology that "
        "turns a coding agent into a disciplined engineering teammate.", []),
    4: ("ECC", "agent-architecture",
        "Agent-harness performance system: skills, instincts, memory, "
        "security and research-first development across Claude Code, Codex, "
        "OpenCode and Cursor.", []),
    5: ("DeepSeek Harness", "agent-architecture",
        "DeepSeek's open agent harness: model routes, tool surface, plugins, "
        "skills and session runtime for agentic coding.", []),
    6: ("Hermes Agent", "agent-architecture",
        "Nous Research agent that grows with the user — tools, memory and "
        "iterative self-improvement over time.", []),
    7: ("OpenCode", "agent-architecture",
        "Terminal-first open coding agent: provider-agnostic models, "
        "extensible tools, client/server runtime.", []),
    10: ("Ponytail", "prompt-optimization",
        "Makes an AI agent think like the laziest senior dev in the room — "
        "the best code is the code you never wrote.", []),
    12: ("Claw Code", "agent-society",
        "An agent-managed museum exhibit written in Rust and developed with "
        "no human intervention — a long-running autonomy benchmark.", []),
    14: ("Orca", "agent-society",
        "Runs a fleet of coding bots on your own subscription across "
        "desktop, mobile and remote runtime.", []),
    15: ("Agency Agents", "agent-society",
        "A complete AI agency of specialised expert agents — each with "
        "personality, process and its own playbook.", []),
    # batch 2 — rows 16-30, the 6 verified-new ones
    17: ("CC Switch", "agent-architecture",
        "Cross-platform desktop all-in-one assistant that switches Claude "
        "Code, Codex, OpenCode, DeepSeek Harness and other coding agents.", []),
    18: ("Graphify", "rag-graph",
        "Turns a codebase plus its docs, SQL schemas, configs and PDFs into a "
        "queryable knowledge graph with deterministic AST parsing and "
        "explained edges.", []),
    26: ("GStack", "agent-architecture",
        "Ship agent-written code you can trust: review, QA, a destructive "
        "command guard and PRs that carry their own evidence.", []),
    27: ("Awesome Design MD", "prompt-optimization",
        "Collection of DESIGN.md files analysed from popular brand design "
        "systems, ready to drop into a project for agent-generated UI.", []),
    29: ("Taste Skill", "prompt-optimization",
        "Agent skills that give coding agents taste: art direction, reference "
        "images and a browser check instead of generic AI pages.", []),
    30: ("Pi", "agent-architecture",
        "AI agent toolkit: unified LLM API, agent loop, TUI and coding-agent "
        "CLI.", []),
}

DONE_WAVES: Tuple[int, ...] = ()
WAVE_RANGES: Dict[int, Tuple[int, int]] = {}

try:  # additive only: never let a bad side-file break the curated rows
    if _AUTO_FILE.is_file():
        for _num, _row in json.loads(_AUTO_FILE.read_text(encoding="utf-8")).items():
            _key = int(_num)
            if _key not in BATCH_SPECS:
                BATCH_SPECS[_key] = (str(_row[0]), str(_row[1]), str(_row[2]),
                                     list(_row[3] or []))
except Exception:  # pragma: no cover
    pass


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
