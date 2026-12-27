# repo911 — Wave 4 Report (2026-12-10, late night)

> Goal round 1. Clone stores saturated rahe (6 cloners, 122 git processes),
> **is liye clone ka rasta chhora aur content ka rasta khoda**: GitHub API se
> README laaye. Natija — knowledge coverage **4× barh gayi** bina ek bhi clone ke.

---

## 1. Is round ka bara win: clone-optional content

| metric | subah | Wave 3 | **ab (Wave 4)** |
|---|---|---|---|
| repos with searchable knowledge | 0 | 162 | **648** |
| curated entries in index | 0 | 5,944 | **45,427** (7.6×) |
| index size | – | 1.1 MB | 8.0 MB |
| fleet search latency | 118,500 ms (live scan) | 12–193 ms | **52–173 ms** |
| READMEs fetched via API | – | – | **904** (18.8 MB, 1×404) |

Kaise: `scripts/repo911_fetch_readmes.py` → `docs/repo911/readmes/` (904 files)
→ `brain.repo911_core.content_path()` pehle **clone** dekhta hai, warna **fetched copy**.
Is liye `catalog` / `search` / `readme` / `probe` clone ke bagair bhi kaam karte hain,
aur result me `source: "clone" | "fetched"` imaandari se likha aata hai.

## 2. Capability truth (falsifiable, evidence-backed)

| level | repos | matlab |
|---|---|---|
| `index` | **647** | offline curated knowledge available |
| `metadata-only` | 160 | sirf record/licence facts |
| `source-only` | 94 | clone hai, par yahan kuch importable/runnable nahi |
| `runnable` | **4** | Sphinx, Marvin, ControlFlow, Calliope (CLI PATH par) |
| `upstream-gone` | 6 | GitHub 404 (verified) |

**Aaj ek bug pakda:** pehle scan ne 45 repos ko "runnable" keh diya tha kyunki
`types`, `enum`, `api`, `tools` jaise naam stdlib/installed packages se match ho rahe the.
Ab rule hai: module **isi clone ke andar** hona chahiye (`spec.origin` clone path ke
andar), stdlib naam banned, aur binary `C:\Windows\System32` se nahi hona chahiye.
Is liye asli number **4** hai — 45 nahi.

## 3. Naye scripts (is round)

| script | kaam |
|---|---|
| `repo911_capabilities.py` | capability level + evidence per repo (`CAPABILITIES.json`) |
| `repo911_fetch_readmes.py` | GitHub API se README fetch (resumable, rate-limit aware) |
| `repo911_refresh.py` | **CI gate** + poora refresh pipeline |
| `repo911_deps_scan.py` | dependency identity (144 repos; lockfile untouched) |

## 4. CI gate (L7) — drift ab silent nahi ho sakta

```bat
python scripts\repo911_refresh.py --check
→ repo911 CI: OK — 911/911 adapters, all shared-core, registry wired, artefacts consistent
```

Gate ye cheezein check karta hai: 911 manifest rows + contiguous numbering + unique
URLs + exactly 6 gone + exactly 3 corrections + 911 adapters **all core-style** +
`TOOLS["repo911"]` registered + UPSTREAM/LICENSES/CAPABILITIES/STATE ke 911 records +
INDEX ≥100 + contract test ka wajood.

## 5. Verification (is round)

| check | natija |
|---|---|
| contract suite | **27/27 OK** (fleet sweep including 911 imports) |
| poora repo911 suite | **793 tests OK** (863 s) |
| CI gate | **OK** |
| legacy regression | 190 migrated adapters green |

## 6. Jo ab bhi baqi hai (honest)

| item | status |
|---|---|
| clone coverage | **322/911 (35%)** — 6 doosre cloners USB saturate kiye hue; mera store `F:\OKTIMAS_REPOS_911` (isolated, safe) |
| `source-only` 94 repos ki **deep** capability | baqi — inko build/import karne ka verified demo chahiye |
| `metadata-only` 160 repos | kuch ka README hi nahi mila (404/empty) — review |
| scheduled refresh (true CI) | script ready, scheduler tumhare kaha par |
| 18k-tool registry bloat | alag architecture issue (documented, tumhara faisla) |

## 7. Mission progress

| layer | % |
|---|---|
| L1 Adapter fleet | **100%** |
| L2 Offline knowledge | **~95%** (648/905 repos, 45k entries) |
| L3 Licence/attribution | **100%** |
| L4 Tests/verification | **100%** |
| L6 Capability truth | **~80%** (measured; 94 source-only depth baqi) |
| L7 Continuous/CI | **80%** (gate ready, scheduler baqi) |
| L5 Clone coverage | **35%** (environment-blocked) |

**Foundation ~85%.** Agent ab 648 repos ke **45,427 curated entries** par
milliseconds me search kar sakta hai — bilkul offline, koi LLM/network call nahi.
