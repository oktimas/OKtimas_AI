"""Curated specs for the five remaining rows of Hassan's 164-list (2026-12-16).

Source order: `docs/empire_user_list_164.txt` — the numbers below are the
user's own positions in that list (33, 67, 102, 132, 157), never renumbered.

SPECS[user_num] = (slug, name, domain, summary, license, license_detail, extra_ops)

Licence truth comes from `brain/data/empire_batch_164_audit.json`, written by
`scripts/verify_lesson_164_urls.py` from the GitHub API on 2026-12-16:

    tavily-ai/tavily-python          MIT      1440 stars
    jsvine/pdfplumber                MIT     10975 stars
    eliasdabbas/advertools           MIT      1512 stars
    declare-lab/MELD                 GPL-3.0  1107 stars  (bridge: no code copied)
    asgeirtj/system_prompts_leaks    CC0-1.0 74699 stars

The other 159 rows of the list are already in the manifest from earlier lists
(168 / 650b / 650c / 920 / 161_852…); re-seeding them would create a second
bridge for one repo, which the programme forbids.
"""
from __future__ import annotations

LIST_ID = "164"
SOURCE = "user list 164 (2026-12-16)"

SPECS = {
    33: (
        "tavily-ai/tavily-python", "tavily-python", "web-search",
        "Tavily search client (tavily-ai) — validated search requests, query "
        "rewrites, result dedupe/ranking into numbered citations, and "
        "sentence-level grounding of a research answer.",
        "MIT", "MIT (GitHub API license.spdx_id, 2026-12-16)", [],
    ),
    102: (
        "eliasdabbas/advertools", "advertools", "marketing-seo",
        "advertools (eliasdabbas) — robots.txt groups with an allow/disallow "
        "decision, sitemap/sitemap-index parsing, captured-SERP result extraction "
        "with ad counting, and a politeness-first crawl budget plan.",
        "MIT", "MIT (GitHub API license.spdx_id, 2026-12-16)", [],
    ),
    132: (
        "declare-lab/MELD", "MELD", "affect-speech",
        "MELD (declare-lab) — the seven-emotion label contract with sentiment "
        "mapping, multi-party dialogue turn-taking/emotion features, and an offline "
        "lexicon+negation emotion tagger. GPL-3.0 bridge: label names only, no "
        "upstream code or data is copied.",
        "GPL-3.0", "GPL-3.0 (GitHub API license.spdx_id, 2026-12-16) — bridge, "
                   "no code copied, attribution kept", [],
    ),
    157: (
        "asgeirtj/system_prompts_leaks", "system_prompts_leaks", "prompt-corpus",
        "system_prompts_leaks (asgeirtj) — treats leaked system prompts as "
        "untrusted data: section indexing, section-level diff, and a defensive "
        "instruction-injection scan that scores hostile patterns without ever "
        "obeying them.",
        "CC0-1.0", "CC0-1.0 (GitHub API license.spdx_id, 2026-12-16) — public "
                   "domain dedication, attribution kept as courtesy", [],
    ),
}

# Row 67 (jsvine/pdfplumber) is NOT seeded here: a parallel session bridged it
# under list 650m (domain `office-docs`) while this batch was being built.  The
# programme allows ONE bridge per repo, so the honest move is to extend that
# existing row with this batch's three real PDF ops instead of duplicating it.
# `scripts/seed_lesson_164_specs.py` merges EXTENSIONS into the live row.
EXTENSIONS = {
    "jsvine/pdfplumber": {
        "extra_ops": ["pdf_extract_plan", "table_clean", "pdf_probe"],
        "license": "MIT",
        "license_verified": True,
        "license_detail": "MIT (GitHub API license.spdx_id, 2026-12-16)",
        "license_source": "api",
        "list_ids": ["650m", "164"],
        "user_num_164": 67,
    },
}

__all__ = ["SPECS", "EXTENSIONS", "LIST_ID", "SOURCE"]
