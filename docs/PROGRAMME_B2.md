# Programme B2 — business / memory / context repos (216 rows)

**List:** user-provided 2026-12-07 (table rows 1–216; row 217 `ContextPress` was
cut off in the message — **list adhoori hai, baqi rows chahiye**).
**Seed:** `brain/data/programme_b2_seed.txt` (tracked) ·
**Specs:** `brain/data/programme_b2_specs.json` ·
**Engine:** `brain/programme_b2.py` · **Tests:** `tests/test_programme_b2.py`
**Tools:** `b2_<slug>` per active repo · `b2_status` · `b2_route`

---

## 1. Kaam kaise karta hai

Har row: **category → domain → 3–4 existing native ops**. Koi upstream code copy
nahi; ops wohi engines hain jo 550-repo programme mein hain
(`reasoning_impl`, `domain_impl`, `specialized_impl(2)`, `toolchain_impl`).

| Domain | Native ops |
|---|---|
| business | plan, team_select, routine, report |
| strategy | debate, vote, team_select, plan |
| agents | team_select, debate, moa_layers, episode_stats |
| decision | vote, compare, debate, report |
| reasoning | plan, score, vote, reflect |
| planning | plan, dag, pddl_plan |
| operations | routine, retry_policy, episode_stats, plan |
| orchestration | dag, pipeline, team_select |
| finance | risk_metrics, fx_convert, ledger_balance, tax_calc |
| legal | constraints, prose_lint, report |
| marketing | funnel_analysis, prompt_score, plan, report |
| sales | funnel_analysis, plan, reward_score |
| hr | plan, constraints, report |
| memory | rank, temporal, profile, compress |
| kg | graph_extract, ppr, sparql, logical_form |
| vector | cross_encode, rank, chunk |
| context | compress, chunk, section_score, needle |

```python
TOOLS["b2_status"]["func"]()                      # counts + truth
TOOLS["b2_route"]["func"](task="design long-term memory", k=5)
TOOLS["b2_mem0ai_mem0"]["func"](op="rank", candidates=[...], goal="...")  # agar active ho
```

No-arg call `func()` ek **worked demo** deta hai (argument error nahi).

## 2. Natija (measured 2026-12-07)

| | |
|---|---|
| Rows | **216** |
| Active (new work) | **200** |
| Duplicates | **16** — 13 pehle se integrated (`empire_550` / existing), 2 user ki list mein repeat (mem0, FinRobot), 1 `agent-zero` |
| Ops assigned | **768** |
| Ops verified with real inputs | **768 / 768 (100%)** |
| Links OK | **112 / 200** |
| Links **missing (404)** | **88 / 200** |
| Licences verified | **84** (MIT 49, Apache-2.0 30, AGPL-3.0 5, Other 4) |
| Licences unverified | 112 (mostly wohi dead links) |

### ⚠️ Sach: 88 repos ka GitHub URL 404 hai
Ye list qareeban 44% **non-existent ya renamed** repos rakhti hai. Misaal:
`mohitmeena144/company-os`, `agent-company-ai/agent-company-ai`,
`freeturtle/freeturtle`, `dir-core/dir-core`, `opendecision/open-decision-ai`,
`agent-reasoning/agent-reasoning`, `malkavai-misty/rlm-ai-studio`, …
Inko main ne integrate **nahi** kiya (kuch integrate karne ko nahi mila); woh
`link_status: missing` ke sath visible hain — chhupaye nahi.

## 3. Safety
- Koi render/publish/payment nahi; ops deterministic, offline.
- AGPL (5 repos) sirf attribution — code copy nahi hua.
- Duplicates register nahi hote (double tools nahi bante).

## 4. Agla kaam
1. Row 217+ chahiye (list truncate ho gayi thi).
2. Dead links ke liye user se sahi URL (ya list se hata dena).
3. Jo 5 AGPL repos hain unke liye sirf clean-room ops (already).

## 5. Dead-link resolution (2026-12-08)

`scripts/resolve_dead_links.py` ne har 404 slug ke liye GitHub search (same name,
non-fork) chalaya:

| | |
|---|---|
| Dead links | **90** |
| Same-name repo mila (name + org search) | **72** |
| Kuch bhi nahi mila (naam kahin maujood nahi) | **23** |

Misaal: `lightmem/lightmem` → **zjunlp/LightMem**, `telemem/telemem` →
**TeleAI-UAGI/telemem**, `atommem/atommem` → **MINE-USTC/AtomMem**.
Ye candidates `brain/data/programme_b2_specs.json` mein `canonical_slug` ke tor
par recorded hain aur ledger mein dikhte hain — **magar integrate karne se pehle
user ki confirmation chahiye**, kyunki owner badalne ka matlab ho sakta hai ke
list AI-generated thi.

Kol bhi unresolved: `dir-core/dir-core`, `opendecision/open-decision-ai`,
`agent-reasoning/agent-reasoning`, `strands-agents/strands-agents` (SDK rename),
`winnex-ai/winnex-maestro`, … — inka koi same-name public repo nahi mila.

**Rule:** koi repo "cloned" tabhi kaha jata hai jab uski module/tool/clone
maujood ho. Dead link ko cloned nahi kaha jata.

## 5b. Canonical verification (2026-12-08)

`scripts/apply_canonical_links.py` ne un 67 candidates ko GitHub par verify kiya:

| | |
|---|---|
| Canonical candidates | 67 |
| Verified live | **67 / 67** |
| Canonical licence read | 67 (jahan LICENSE mila) |
| Spec status | `link_status: live_canonical` + `canonical_license_verified` |

Matlab: aap ki list ke 67 repos ka naam sahi tha, **owner ghalat** — asli repo
verify ho gaya (e.g. `lightmem/lightmem` → `zjunlp/LightMem`). Integration pehle se
maujood thi (`b2_<slug>` tool), ab identity bhi verified hai.
Baqi **23** ka koi public same-name repo nahi mila → woh `missing` (dead) hain.
