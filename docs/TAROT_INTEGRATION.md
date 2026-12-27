# Tarot Notes integration — daman-ovo-0404/tarot-skill

**Date:** 2026-12-25
**Upstream:** https://github.com/daman-ovo-0404/tarot-skill
**License (code/docs):** MIT + NO CLAUDE License (MITNC-1.0,
`SPDX-License-Identifier: LicenseRef-MITNC-1.0`), Copyright (c) 2026
tarot-skill contributors — full text preserved verbatim at
`skills/tarot/LICENSE` and `external/tarot-skill/src/LICENSE`.
**License (artwork):** 78 card illustrations are **not** covered by the code
licence; `skills/tarot/assets/deck-v0.1/ARTWORK.md` allows displaying and
distributing them as part of the Tarot Notes (tarot-skill) Skill/web app/plugin
only, all other rights reserved.
**Version integrated:** main branch snapshot 2026-12-21 (repo tarball
`daman-ovo-0404__tarot-skill.tar.gz`, 9.4 MB).

## Licence compatibility verdict (honest)

* **Code: usable for OKTIMAS** with obligations: (1) keep the copyright +
  permission notice and Section 2 (NO CLAUDE exclusion) in every copy /
  substantial portion; (2) never sublicense/transfer the Work to Anthropic PBC
  or its Affiliates. OKTIMAS is Hassan's personal project, not an Anthropic
  entity; it does not sublicense to Anthropic. Section 2(c) explicitly allows
  independent third-party licensees to use the Work with their own chosen tools
  for their own non-Anthropic purposes.
* **It is NOT an OSI-approved open-source licence** (it adds an excluded-party
  restriction) — recorded honestly; do not describe it as plain MIT.
* **Artwork** is redistributed strictly inside the skill directory as part of
  the Skill, which the artwork notice permits; do not reuse the illustrations
  outside the skill.

## What was integrated

| Piece | Where |
|---|---|
| Skill (SKILL.md, scripts, references, artwork deck, tests, notices) | `skills/tarot/` — auto-discovered by `brain/skill_hub.py` |
| Native Python bridge | `brain/tarot_integration.py` |
| Registry tool | `tarot` in `brain/tool_registry.py` |
| Full upstream clone (source reference incl. plugin/docs/coverage) | `external/tarot-skill/src/` (gitignored) |
| Tests | `tests/test_tarot_integration.py` (13 tests) + upstream 21 tests |

The skill's own `scripts/draw.py` and `scripts/self_draw.py` are loaded
directly by the bridge (no copy/fork of the algorithm), so the skill and the
tool share one engine.

## Tool: `tarot`

Params: `op, spread, question, seed, mode, time_factor, deck, commitment, picks`.

| op | what it does |
|---|---|
| `info` | upstream / licence / skill path / 78 cards / 6 spreads |
| `spreads` | 6 spreads with positions: 单张牌 single(1), 三牌阵 three(3), 五牌阵 diamond(5), 月亮牌阵 moon(4), 马蹄形 horseshoe(7), 凯尔特十字 celtic(10) |
| `cards` | 78 unique engine keys (22 majors + 56 minors) |
| `draw` | real draw, no replacement. `spread`, `question`, `seed`, `mode=uniform` (default) / `limited` / `legacy` / `""` (old weighted algorithm, omits `mode`), `time_factor=morning|afternoon|night`, `deck=visual` (default, verified artwork + `spread_url`) or `text` |
| `prepare` | user-pick flow: shuffles once, returns `commitment` + `positions` + `count`, hides the seed; wait for the user's numbers |
| `reveal` | `commitment`, `picks='17,3,52'` → flips the user's slots against the saved session, consumes the session file |
| `replay` | reproduce any completed spread from `spread`, `seed`, `time_factor`, `commitment`, `picks` |

Safety/behaviour notes from the skill (kept): tarot is a mirror not a crystal
ball; no medical/legal/investment decisions; self-harm expressions → pause and
point to emergency help; show `seed`/`time_factor`/`mode`, show artwork first
unless the user wants text; never re-draw to fish for nicer cards.

## Verification (measured 2026-12-25)

* `python -X utf8 -m unittest tests.test_tarot_integration -v` → **13/13 PASS**
  (skill files + license + 78 artwork files + manifest, upstream seed vector
  `draw_cards("three","事业",123,"night") == ["女皇","太阳","星币七"]`,
  determinism, all 6 spread counts, visual verification + `spread_url`,
  prepare→reveal→replay roundtrip, invalid picks rejected, session consumed,
  skill_hub discovery `search("tarot")` → `tarot`, registry
  `run_tool("tarot", op="info")`).
* Upstream skill suite: `cd skills/tarot && python -m unittest discover -s tests`
  → **21/21 PASS**.
* `brain/skill_hub.search("tarot")` → top hit name `tarot`, root `skills`.

## Storage / clone

* Local skill install: `skills/tarot/` (tracked).
* Full clone: `external/tarot-skill/src/`.
* T: tarball copy queued for `T:/OKTIMAS_REPOS_STANDALONE/` when TeraBox mount
  is back (T: was unmounted on 2026-12-25).

## Limitations

* License is source-available with an Anthropic exclusion, not OSF-approved
  MIT; keep the notice and respect Section 2.
* Card artwork rights remain with the original rights holders; only usable as
  part of the Tarot Notes skill (we distribute it only inside `skills/tarot/`).
* `ensure python Pillow>=9.1` only needed for image rendering (`render.py` /
  visual descriptions); the draw engine itself is stdlib-only.

*— 2026-12-25. ALLAH hamare saath hai.*
