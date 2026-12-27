# repo911 — Hassan's 911-repo integration

> 911 GitHub repos, ek ek kar ke, OKtimas ke **native capabilities** bana rahe hain.
> Har repo: license verified → clone tier decide → adapter → registry → test → doc.
> Koi code copy nahi hota. Koi jhoot nahi. Jo nahi hua, wo "nahi hua" likha hai.

---

## 1. Ye kya hai (ek nazar mein)

| cheez | jagah |
|---|---|
| canonical list (911) | `docs/repo_queue_parts/batch_911_list_2026-12-07.txt` |
| normalised manifest | `docs/repo911/MANIFEST.json` |
| upstream truth (exists / license / size) | `docs/repo911/UPSTREAM.json` |
| adapter + clone + test truth | `docs/repo911/STATE.json` + `REPORT.md` |
| clone tiers (A/B/C/D/X/Z) | `docs/repo911/CLONE_PLAN.json` |
| attribution ledger | `docs/repo911/LICENSES.md` |
| shared implementation | `brain/repo911_core.py` |
| agent-facing tool | `brain/repo911_gateway.py` → registered as `repo911` in `brain/tool_registry.py` |
| 911 declarations | `brain/repo911_<number>_<name>.py` (all shared-core since 2026-12-10) |
| knowledge index | `docs/repo911/INDEX.json` (parsed curated lists, searchable in ms) |
| fetched READMEs | `docs/repo911/readmes/` + `READMES.json` (clone-optional content) |
| capability truth | `docs/repo911/CAPABILITIES.json` (runnable/index/source/metadata) |
| dependency identity | `docs/repo911/DEPENDENCIES.json` + `OPTIONAL_EXTRAS.txt` |
| CI gate | `python scripts/repo911_refresh.py --check` |
| contract tests | `tests/test_repo911_contract.py` + 190 per-repo contract tests |
| verified corrections | `docs/repo911/CORRECTIONS.json` (same-repo moves only) |

## 2. Architecture — 911 capabilities, ek implementation

```
agent  ──►  TOOLS["repo911"]            (brain/tool_registry.py)
                │
                ▼
        brain/repo911_gateway.py         one namespaced tool
                │
                ▼
        brain/repo911_core.py            ALL behaviour lives here (once)
                │
   ┌────────────┼─────────────┬──────────────┐
   ▼            ▼             ▼              ▼
MANIFEST   UPSTREAM.json   local clone   approval gate
 (911)      (license)      (D:/OKTIMAS_REPOS)
                ▲
                │
   brain/repo911_<n>_<name>.py           911 thin declarations
        (info / catalog / search / readme / probe)
```

**Kyun 911 alag TOOLS entries nahi?**
`get_tools_description()` har entry ko agent prompt mein likhta hai. 911 extra
entries ≈ +90 KB *har turn*. Is liye ek namespaced gateway (`repo911`) hai —
agent `action` + `repo` (number / slug / owner/repo) se kisi bhi repo tak
pahunchta hai. Per-repo Python API phir bhi importable hai, capability kam nahi
hui — sirf prompt halka rakha hai.

## 3. Agent kaise use kare

```python
from brain.tool_registry import run_tool

run_tool("repo911", action="list", query="rag")           # 911 mein se dhundo
run_tool("repo911", action="categories")                   # category counts
run_tool("repo911", action="info", repo=17)                # record
run_tool("repo911", action="probe", repo=17, approved=True)     # local capability
run_tool("repo911", action="search", repo=17, query="vector", approved=True)
run_tool("repo911", action="search", query="vector database", approved=True)  # FLEET-WIDE
run_tool("repo911", action="readme", repo=17, approved=True, max_chars=3000)
run_tool("repo911", action="license", repo=17)
run_tool("repo911", action="capability")               # fleet capability levels
run_tool("repo911", action="tarball", repo=17)         # full-source archive + root files
run_tool("repo911", action="tarball")                  # how many archives are present
run_tool("repo911", action="stats")                    # totals (index, caps, tools)
```

### Fleet-wide offline knowledge search (measured 2026-12-10)

`action="search"` **bina `repo`** ke poore 911-set ke curated indexes par chalta hai:

| | |
|---|---|
| source | `docs/repo911/INDEX.json` (persistent, incremental) |
| repos indexed | 211 (162 with parseable entries) |
| entries | 5,944 curated links |
| latency | **12–193 ms** (live scan was 118,500 ms → **~600× faster**) |
| network / LLM | **zero** — sab local clone se |

Rebuild: `python scripts/repo911_build_index.py` (incremental: sirf badle hue README re-parse hote hain).

Selectors: `17`, `"#17"`, `"danielskry__awesome-rag"`, `"danielskry/Awesome-RAG"`.
Bare naam jo duplicate hai (jaise `awesome-mcp-servers`) par tool **guess nahi**
karta — saaf error deta hai aur candidates batata hai.

### Clone stores (multi-root)

Clones do jagah ho sakte hain; core dono dhoondta hai (F: pehle, phir D:):

1. `$env:OKTIMAS_REPO911_CLONE_ROOT` (agar set ho)
2. `F:/OKTIMAS_REPOS` — naya store (USB; D: full hone ki wajah se, Hassan ka faisla)
3. `D:/OKTIMAS_REPOS` — legacy store (purane clones yahin hain)

Repo kisi bhi store mein mile to chalega — dobara clone nahi hoga.

### Tarball store (15 GB CloudStore / USB / TeraBox drives) — clone alternative

Git clone cloud mount par reliably nahi chalta (rclone atomic-lock issue:
`could not lock config file … File exists`). Is liye full source ek **single
`.tar.gz`** per repo ke taur par 15 GB+ drives par rakha jata hai:

```
<store>/OKTIMAS_TARBALLS/<slug>.tar.gz
docs/repo911/TARBALLS.json     (number, slug, bytes, sha256, file, store)
```

Stores: **T:** (1 TB TeraBox — Hassan ka hukam: "ab jo karna hai 1 TB wale folder me
karna"; ~1,020 GB free), **E:** (30 GB USB), **15 GB CloudStore** — picker
`repo911_tarball_store.py` **1 TB volume ko pehle** chunta hai, phir existing store,
phir 15 GB cloud. Remote drives par write retry hota hai aur **vanishing drive par
watcher** (skip + resume) chalta hai:

```bat
python scripts\repo911_t_watch.py --tier A,B    :: 1 TB aane par khud sync (A phir B), flicker par resume
```

File kisi bhi mounted store me mile to dobara download nahi hoti, aur core har drive
letter scan karta hai (P: 15 GB cloud → unmount → E: USB → T: 1 TB TeraBox).

`brain.repo911_core.content_text()` ka order: **clone → fetched README → tarball README**
(tarfile se on-the-fly, extract kiye bagair). Tarball present hone par `probe` me
`tarball: true` aata hai.

```bat
python scripts\repo911_tarball_store.py --tier A             :: 334 chhote repos (≈4.8 GB)
python scripts\repo911_tarball_store.py --only 17            :: ek repo
python scripts\repo911_tarball_store.py --tier A --store T:\OKTIMAS_TARBALLS
```

### Clone map — stale entries aur phantom paths

Drive letters badalte rehte hain (F: USB ek din unmount, T: 1 TB naya). Is liye
`CLONEMAP.json` ke roots ko load par validate kiya jata hai: jo root ab mounted
nahi wo table drop, aur jo local disk fast hai (D: 3,066 dirs = 0.01 s) uspar live
listing se stale entries hata di jati hain. Result: **355/911 clones, 0 phantom**
(pehle 62 phantom F: paths + 53 stale D: paths report ho rahe the).

```bat
python scripts\repo911_clone_scan.py   :: fresh map (fast: listdir only)
```

### Clone ke bagair bhi content (2026-12-10)

Jab clone stores saturated ho jayein (aaj 6 doosre cloners, 122 git processes),
content GitHub API se aa jata hai:

```
docs/repo911/readmes/<number>_<slug>.md   ← fetched README (raw, capped 400 KB)
docs/repo911/READMES.json                 ← fetch ledger (http, bytes, time)
```

`brain.repo911_core.content_path()` pehle clone dekhta hai, warna fetched copy.
Is liye `catalog` / `search` / `readme` / `probe` **clone ke bagair bhi kaam karte hain** —
aur result me `source: "clone" | "fetched"` saaf batata hai ke evidence kahan se aaya.

### Capability levels (measured, guess nahi)

`docs/repo911/CAPABILITIES.json` — har repo ka level + evidence:

| level | matlab | ab (2026-12-16) |
|---|---|---|
| `runnable` | local package import hota hai ya CLI binary PATH par hai (evidence ke saath) | 4 |
| `index` | curated links parse hue (offline searchable entries) | 838 |
| `documented` | README prose searchable (links nahi, docs hain) | 62 |
| `source-only` | clone hai, code hai, par yahan kuch importable/runnable nahi | 0 |
| `metadata-only` | clone nahi, README bhi nahi — sirf record/licence facts | 1 |
| `upstream-gone` | GitHub 404 (verified) | 6 |

**905/911 repos ke andar agent-usable content hai.**
102 repos ke paas verified **build command** bhi hai (`install_hint`), magar kuch install nahi kiya jata (Tier 2).

```python
run_tool("repo911", action="capability")            # fleet summary
run_tool("repo911", action="capability", repo=549)  # per repo + evidence
run_tool("repo911", action="search", query="build nethack", approved=True)  # prose hit
```

#### Search semantics

Query tokenise hoti hai (stopwords hata kar) aur **AND** match karti hai — phir bhi
repo-blob prefilter ki wajah se **14–191 ms** me 66k entries scan hoti hain.
Result me `kind: "entry" | "prose"` batata hai ke curated link mila ya README text.

### Clone map (speed ke liye zaroori)

```bat
python scripts\repo911_clone_scan.py   :: CLONEMAP.json (root -> slug -> path), ~1800 clones
```
`clone_dir()` live scan nahi karta — CloudStore mount par ek `os.scandir` **106 s** le raha tha,
CLONEMAP se **59 ms**. Map stale ho to upar wala command chala do.

### CI gate (drift kabhi silently na aaye)

```bat
python scripts\repo911_refresh.py --check   :: fail karta hai agar 911/911, core-style, registry, artefacts drift karein
python scripts\repo911_refresh.py --full    :: poora refresh (manifest → upstream → index → licenses → capabilities → audit)
```

## 4. Trust rules (non-negotiable)

1. **Approval gate** — upstream content (README/README index) padhne ke liye
   `approved=True` chahiye. Bina approval: `PermissionError`, kuch nahi padha jata.
2. **No implicit LLM / network** — adapter kabhi khud API/LLM call nahi karta.
   Sab kuch local clone se, read-only.
3. **No vendoring** — upstream code copy nahi hota, sirf probe/scan. Is liye
   copyleft (GPL/AGPL) repos bhi safe hain: hum unka code ship nahi karte.
4. **License evidence** — license GitHub API / clone ke LICENSE se aata hai.
   Jahan evidence nahi, wahan `unverified` likha jata hai — guess nahi.
5. **Honest failure** — clone nahi hai to error kehta hai "clone not found at …",
   fake result nahi deta.

## 5. Clone tiers (disk sach)

D: par ~23 GB free hai; 911 repos mein chromium/V8/WebKit/gcc jaisa 100+ GB
maangta hai. Is liye:

| tier | condition | action |
|---|---|---|
| A | ≤ 60 MB | `git clone --depth 1` |
| B | ≤ 400 MB | `--depth 1 --filter=blob:none` |
| C | ≤ 2 GB | blobless + sparse (docs/manifests only) |
| D | > 2 GB | metadata only (no clone) |
| X | deny-list (engines/toolchains) | metadata only |
| Z | already cloned | skip |

Budget guard: aisa clone shuru hi nahi hota jo free space ko `< 8 GB` se neeche
le jaye.

## 6. Reproduce / commands

```bat
python scripts\repo911_manifest.py          :: list -> MANIFEST.json
python scripts\repo911_verify_upstream.py   :: GitHub API -> UPSTREAM.json (resumable)
python scripts\repo911_audit.py             :: truth -> STATE.json + REPORT.md
python scripts\repo911_forge.py             :: missing declarations (never overwrites)
python scripts\repo911_clone.py --plan      :: CLONE_PLAN.json
python scripts\repo911_clone.py --plan --apply   :: tiered clone, budget-guarded
python scripts\repo911_licenses.py          :: LICENSES.md + LICENSES.json
python -m unittest tests.test_repo911_contract -v
```

## 7. Attribution

Har repo ka owner, URL, license `LICENSES.md` mein hai. Hum upstream code
redistribute nahi karte; hum sirf unke public metadata/index ko local clone se
padhte hain. Phir bhi credit dena farz hai — ledger wahi hai.
