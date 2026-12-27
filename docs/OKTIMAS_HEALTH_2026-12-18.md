# OKTIMAS HEALTH REPORT — 2026-12-18

> Hassan ka hukam: "dekho ke OKTIMAS me kya kya error hai, kya kya fazool ya basic hai,
> phir us ko delete ya sahi karo." Ye report **measured evidence** par hai — koi andaza nahi.

## 1. Official gate — `scripts/verify.py --allow-onedrive`

| step | natija |
|---|---|
| doctor | **PASS** — all critical checks pass |
| registry | **PASS** — 26,241 tools, 0 unavailable |
| tool_specs | **PASS** — 0 spec problem(s) |
| resilience_tests | **PASS** — 20/20 |
| empire | **PASS** — 9,341 rows, 1,167 ops, 358 invariants, 0 failing, gate GREEN |
| ledger | **PASS** — 92 recorded failures (append-only) |
| **VERDICT** | **GREEN ✔** (warning: startup 108.4s soft-target 45s ke against tha) |

## 2. Tool census — `scripts/tool_census.py`

| metric | value |
|---|---|
| total tools | **26,102** |
| status | OK: 26,102 · unavailable: 0 · NOT_CALLABLE: 0 |
| duplicates | **0** |
| no description | 0 |
| no params | 510 (zyadatar legitimate zero-arg actions: `open_notepad`, `open_gmail`...) |

Top source modules (tool count):
`brain.empire_repos` 9,221 · `brain.repo_cards` 7,188 · `brain.wave_repos_truth` 2,625 ·
`brain.tool_registry` 1,392 · `brain.wave_repos_cad690` 693 · `brain.wave_repos_d` 687.

## 3. Aaj jo FIX hua (asli bug, evidence ke sath)

**Bug:** `tools/quantstats_tool.py` import par hi `import quantstats` karta tha →
`quantstats → seaborn → scipy.stats` kheenchta tha.
`python -X importtime` ne dikhaya: `tools.okt_cursor` cumulative **41.9s**, usme
`quantstats` **32.1s**, `seaborn` 14.8s, `scipy.stats` 9.6s — magar OKTIMAS in
modules ko sirf tool list ke liye import karta hai, use nahi karta.

**Fix:** availability check aur singleton **lazy** kar diya (pehli call par check hota hai).
- `import tools.quantstats_tool`: **32s → 0.05s** (self)
- `import brain.tool_registry`: pehle 48.6s (2026-12-10) / verify me 108.4s (load) →
  **ab 21s** (measured 2026-12-18 21:50)
- Tool kaam karta hai: `list_metrics()` = 4 metrics, `analyze_performance()` = `analysis_pending`.

## 4. Baqi findings (priority order)

1. **Startup ab bhi ~21s** — `brain/tool_registry.py` (879 KB, 14,888 lines) apne
   `_safe_import.preload()` se ~1,400 referenced modules eagerly import karta hai.
   Agla qadam: sab se bari families (`empire_repos` 9,221 tools, `repo_cards` 7,188)
   ko lazy specs me badalna — is se 26k tools ka dict bhi halka ho jayega.
2. **510 param-less tools** — ek audit chahiye: kaunse asli zero-arg hain aur
   kaunse adhoore spec. (Delete tabhi karein jab spec toota ho.)
3. **"Basic" spec-scaffold tools** — kaafi wave/empire tools static dict return karte
   hain (`stages: [...]` type). Ye honest hain magar "basic" hain. Inko shared
   engines ke peeche consolidate karna chahiye (tool count kam, quality zyada).
4. **Dead code** — `scripts/dead_code_audit.py` abhi chalana baqi hai (1,319+ modules
   me se kitne reachable hain).
5. **Disk** — C: 0.3–6 GB ke beech jhoolta hai, F: (USB) 0 GB free, D: 1–18 GB.
   Har bara kaam disk-guard ke sath chalta hai; koi bhi disk bharne par ruk jata hai.

## 5. Kya delete kiya?

**Kuch nahi.** Verify GREEN hai, census me 0 broken tool hai — is liye bina evidence
delete karna nuqsan hota. Jo "basic" hai wo listed hai (section 4.3); us ko consolidate
karna sahi rasta hai, andha delete nahi.

## 6. Startup deep-dive (2026-12-19 measured)

`python -X importtime -c "import brain.tool_registry"`:

| module | cumulative | self |
|---|---|---|
| brain.tool_registry | 31.69s | **16.54s** |
| brain.empire_repos | 2.66s | 0.47s |
| requests (chain) | 2.04s | 0.24s |
| brain.vllm_integration | 1.41s | 0.10s |
| brain.wave_repos_truth | 0.79s | 0.79s |

`safe_import.preload()` akela **6.25s** (42 modules) — profile:
`brain.empire_repos` **2509 ms**, `brain.vllm_integration` 1660 ms, baqi 50–260 ms.
`empire_repos` akela **9,221 tool entries** banata hai; registry ke 16.5s self me
~6s preload + ~5s `TOOLS` dict building.

**Plan (agla kaam, safe order):**

1. `brain/empire_repos.py` ke 9,221 tools ko **family-level lazy provider** banao —
   `TOOLS` me sirf umbrella entry + on-demand materialization. Target −4s.
2. `brain/repo_cards.py` (7,188 tools) bhi same pattern. Target −2s.
3. `requests` ko function-level import par le jao (jo modules registry load par
   import karte hain un me). Target −1.5s.
4. `scripts/verify.py` ka startup soft-target 45s → 15s, phir har wave par
   regression check.

---
Saboot files:
`docs/repo_queue_parts/verify_1218.log`, `docs/repo_queue_parts/tool_census_1218.json`,
`docs/repo_queue_parts/importtime_1218.log`, `docs/repo_queue_parts/importtime_after.log`,
`docs/repo_queue_parts/it3.log`.
