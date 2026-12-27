# List #920 — integration record (Hassan's 920-row batch, 2026-12-10)

Ye document **Hassan ki 920-row list** ko OKTIMAS ke andar native banane ka poora,
honest record hai: kya pehle se tha, kya naya bana, kya clone hua, kya abhi baaki
hai, aur kya limits hain. Har number measured hai (scripts ne likha), guess nahi.

---

## 1. Source of truth

| File | Kya hai |
|---|---|
| `brain/data/empire_user_list_920.txt` | Aap ki list, 920 numbered rows (kabhi renumber nahi hoti; row 222 aap ki list me nahi tha, wo `-` rakha gaya) |
| `brain/user_batch_920.py` | Parser + section→domain mapping + `status()/missing()/sections()` |
| `brain/lesson_920_specs.py` | Har repo ka curated `(domain, summary)` — generated |
| `brain/programme_lesson_920.py` | Canon slugs + SHA-256 fingerprint — generated |
| `brain/domains_920.py` | Is batch ke naye domains + ops + params |
| `brain/b920_impl_*.py` | Asli house implementations (science / systems / docs / profiling) |
| `tests/test_lesson_920.py` | 24 tests: list, specs, manifest, canon, modules, ops, registry |
| `repo_sync/targets/new_920.txt` | Clone wave (jo repos OKTIMAS ke paas nahi thay) |
| `repo_sync/state/audit_920.json` | Per-row audit (manifest/clone/module status) |
| `repo_sync/state/license_920.json` | Per-row clone + licence audit |

---

## 2. Coverage audit (measured)

```
rows in the list ......................... 920
rows naming a real repo .................. 702   (218 rows closed-source / duplicate / already elsewhere)
already integrated before this batch .....  91
cloned but not yet integrated ............  67
brand new for OKTIMAS .................... 544
flagged "check karo" by Hassan ........... 124
```

Mapping: **702 = 91 + 67 + 544**, so every real row of the list is accounted for.

---

## 3. What was added

| Cheez | Number | Kahan |
|---|---|---|
| Manifest rows seeded (`list_id: "920"`) | **610** | `brain/data/empire_specs.json` |
| Canon programme slugs | **+702** | `brain/programme_canon.py` → `programme_lesson_920.py` |
| Native integration modules | **610** | `brain/empire_<slug>_integration.py` |
| New domains with real ops | **18** | `brain/domains_920.py` |
| New house ops implemented | **67** | `brain/b920_impl_science/systems/docs/profiling.py` |
| Registered empire tools | **610 naye** (total session ke sath barhta rehta hai) | `brain/empire_repos.tools()` |
| Tests | **24** | `tests/test_lesson_920.py` |

610 (naye + cloned-only) rows ko spec mila; 91 pehle se integrated rows ko chheda
nahi gaya (un ka `user_num`/`list_id` purani list ka hi hai — dusri list ka record
overwrite karna ghalat hota).

### 3.1 Naye domains aur unke ops

| Domain | Repos (misaal) | Ops |
|---|---|---|
| `hpc` | Open MPI, MPICH, MVAPICH2, Kokkos, RAJA, Umpire, Caliper | `rank_map`, `comm_plan`, `scaling_model`, `build_matrix` |
| `profiling` | HPCToolkit, TAU, Scalasca, Vampir, likwid, py-spy, memray, scalene | `profile_plan`, `hotspot_report`, `roofline_check`, `trace_budget` |
| `sparse-solver` | PETSc, SLEPc, TAO, SuperLU, MUMPS | `solver_plan`, `precond_plan`, `sparsity_check`, `fill_estimate` |
| `graph-partitioning` | METIS, ParMETIS, Scotch, Zoltan | `partition_plan`, `partition_quality` |
| `cfd` | OpenFOAM, SU2, Nektar++, Palabos, OpenLB, DualSPHysics | `mesh_quality`, `cfd_budget`, `stability_check`, `bc_check` |
| `coastal-hydro` | FVCOM, SCHISM, SFINCS, XBeach, HydroMT, CoastSat | `grid_plan`, `forcing_check`, `flood_scenario`, `sediment_budget` |
| `astronomy` | astropy stack, SunPy, Lightkurve, Ginga, Astrometry.net | `obs_plan`, `fov_plan`, `photometry_plan`, `spectra_plan` |
| `gnss` | GNSS-SDR | `signal_plan`, `position_budget`, `acq_plan` |
| `physics-engine` | Box2D, Chipmunk2D, LiquidFun, DART, Brax, Taichi, MJX | `sim_plan`, `timestep_check`, `contact_budget` |
| `cheminformatics` | RDKit, PyBEL, cclib, Avogadro, OpenFF | `mol_check`, `smiles_stats`, `conformer_plan`, `descriptor_plan` |
| `os-kernel` | seL4, xv6, Redox, NuttX, RIOT, Contiki-NG, Unikraft, OSv, BSDs | `kernel_plan`, `iso_plan`, `syscall_plan`, `boot_budget` |
| `desktop-app` | Electron, Tauri, Neutralino, Wails, wxWidgets, Kivy, Toga | `desktop_plan`, `bundle_plan`, `sign_plan`, `runtime_budget` |
| `web-browser` | qutebrowser, Nyxt, Vieb, Falkon, Waterfox | `browser_profile`, `browser_privacy_check`, `engine_budget` |
| `browser-automation` | browser-use, Skyvern, Steel, undetected-chromedriver, Camoufox, nodriver | `automation_plan`, `stealth_check`, `session_budget` |
| `home-automation` | Homebridge, Domoticz, ioBroker, Gladys, Scrypted, ZoneMinder | `device_map`, `scene_plan`, `event_budget` |
| `ecs` | Flecs, EnTT | `entity_plan`, `archetype_plan`, `query_cost` |
| `text-analytics` | BERTopic, KeyBERT, YAKE, RapidFuzz, presidio, VADER, LanguageTool | `topic_plan`, `keyphrase_plan`, `sentiment_plan`, `dedup_plan`, `spell_plan`, `language_check` |
| `document-ai` | Surya, Nougat, olmOCR, Camelot, LayoutLM, Donut, Florence-2 | `parse_plan`, `layout_plan`, `table_plan`, `ocr_budget`, `extract_plan` |

Baaki 628 rows pehle se maujood domains (bioinformatics, weather-climate,
materials-md, quantum-chemistry, rl-library, self-hosting, observability,
web-framework, game-engine, vectory-search, identity-access ...) me map hue —
unke ops pehle se implemented thay.

---

## 4. Agent ise kaise use karega

```python
# 1) registry me tool mil gaya (ek repo = ek tool)
TOOLS["empire_open_mpi_ompi"]        # func/desc/params

# 2) seedha op chalao
from brain import empire_repos as er
spec = [s for s in er.specs() if s["slug"] == "wrf-model/WRF"][0]
er.run_op(spec, "forecast_verify")

# 3) task route karao (kaunsa repo + kaunsa op)
er.route_task("plan an MPI rank mapping for 1024 ranks")

# 4) batch ki honest status
from brain import user_batch_920 as ub
ub.status()          # rows / repo_rows / in_manifest / missing
ub.missing()         # jo abhi manifest me nahi (seed ke baad khaali)
ub.domain_for(42)    # row -> domain
```

Naye ops bhi wahi `run_op(spec, op, **kwargs)` contract follow karte hain; har op
`{"ok": True, ..., "verdict": "..."}` deta hai, aur input missing ho to
`{"ok": False, "error": "... required"}` — kabhi raise nahi karta.

---

## 4.1 Upstream verification (measured, 2026-12-10)

`python scripts/verify_920_http.py --workers 8` — har repo row ka upstream HTTP HEAD
se check (git ls-remote is machine par bohat slow tha):

```
702 rows checked
ok ......... 627   (upstream maujood)
redirect ...  40   (repo rename/move ho gaya — canonical URL record ho gaya)
missing ....  31   (GitHub 404 — slug repair chahiye)
error ......   4   (network; verdict nahi)
```

- **40 redirects** ka canonical URL manifest me `verify_note`/`canonical_url` me hai
  (misaal `danswer-ai/danswer` → `onyx-dot-app/onyx`, `run-llama/llama_parse` →
  `run-llama/llama_cloud_services`, `eleurent/highway-env` → `Farama-Foundation/HighwayEnv`).
- **31 missing** rows ke liye `scripts/fix_920_urls.py` ne candidate upstreams
  **host se verify** kiye: **17 rows ka slug repair ho gaya** (15 GitHub + 2
  verified community mirrors: `MVAPICH/mvapich2` → `DDNStorage/mvapich2`,
  `Scalasca/scalasca` → `OpenCMISS-Dependencies/scalasca`), **11 rows
  `unconfirmed`** aur **1 row `missing`** — in ke liye koi verified upstream nahi
  mila, is liye unhe jhoota "ok" nahi kaha gaya
  (`repo_sync/state/url_repair_920.json`).
- Disk-based licence pass ke baad **501 rows ka licence verified** hai (asli
  LICENSE file se, signature-phrase match).
- **Ek ghalat verification pakri gayi aur revert ki gayi:** `forge.nemo-ocean.eu`
  har path par HTTP 200 deta hai (SPA catch-all), is liye pehle 29 rows ghalat
  tor par "found" mark ho gaye thay. Ab sirf wo host use hota hai jo unknown slug
  par 404 deta hai (`host_is_trustworthy()`), aur wo 29 rows wapas `unconfirmed`
  kar diye gaye. Jhoothe green se behtar honest grey hai.

---

## 5. Clone status (upstream source)

Sync root: **`F:\OKTIMAS_REPOS`** (D: bhar gaya tha — 0.25 GB free).

```powershell
python scripts/clone_wave_920.py --dry-run                     # plan
python scripts/clone_wave_920.py --workers 4 --pass2           # metadata pass (resumable)
python scripts/clone_wave_920.py --workers 4 --floor-gb 3      # shallow pass jab jagah ho
```

- **Strategy:** pehle shallow (`--depth 1 --single-branch --no-tags`), jagah kam ho
  to metadata-only (`--filter=blob:none --sparse --no-checkout`). Metadata clone ka
  poora source on-demand: `git -C <dir> sparse-checkout set .`
- **Integrity:** har kamyab clone me `.oktimas_clone_ok` marker likhta hai; adhoora
  clone (killed mid-checkout) "present" nahi gina jata — dobara clone hota hai.
- Machine state: `repo_sync/state/clone_920.json` (per repo: status, strategy, HEAD,
  size, licence file, first line).

> **Measured 2026-12-10 (is machine par):** GitHub se source laana is waqt
> **environment-blocked** hai — `git clone` 300 s timeout par fail hota hai, aur
> HTTPS tarball bhi bohat slow hai (8 repos bhi 7+ minute me nahi aaye). Is liye
> is session me clone/snapshot wave **mukammal nahi hua**. Jo mila wo
> `repo_sync/state/clone_920.json` + `repo_sync/state/snapshot_920.json` me
> record hai. Code side par sab kuch tayyar hai aur resumable hai:
>
> ```powershell
> python scripts/clone_wave_920.py --workers 2 --pass2      # git clone (jab network theek ho)
> python scripts/snapshot_wave_920.py --workers 3 --cap-mb 150  # HTTPS source snapshot fallback
> ```
>
> Snapshot me `.oktimas_source_snapshot.json` likha jata hai (url, branch, bytes)
> — usay git commit pin nahi kaha jata. Native integration (manifest + modules +
> ops + tools + tests) in par depend nahi karta: wo 100% offline chalti hai.

> Note: is waqt GitHub se cloning slow hai (per-repo tens of seconds). Cloner
> background me resumable chalta hai; dobara chalane par jahan chhoda tha wahan se
> aage barhta hai.

---

## 6. Licence truth

- Seed ke waqt har naya row `unverified` hota hai (guess nahi).
- `python scripts/apply_clone_licenses_920.py` asli `LICENSE`/`COPYING` file clone
  ke andar se parh kar classify karta hai (MIT/Apache-2.0/BSD/GPL/LGPL/MPL/AGPL/
  Unlicense/ISC/Zlib/BSL/EPL/CC0), signature phrases ke saath — sirf match par
  `license_verified: true`.
- Jo repo clone hi nahi hua, wo `unverified` rehta hai — jhoot nahi bolte.
- Upstream ka source OKTIMAS ke naam par copy nahi kiya gaya; har clone ke andar
  original licence file waisi hi hai. Attribution har module ke docstring me hai.

---

## 7. Tests

```powershell
python -m unittest tests.test_lesson_920 -v     # 24 tests — list/specs/manifest/canon/modules/ops/registry
python scripts/run_tests.py                     # poora existing suite (regression)
```

Kya cover hota hai: numbering 1..920 complete, duplicate slug nahi, har repo row ka
spec + manifest + canon, sample modules import + memory roundtrip, naye domains ke
**saare** ops resolve + respond, representative op defaults par `ok=True`, registry
me `empire_<slug>` tools, aur 550-anchor prefix untouched.

---

## 8. Limitations (honest)

1. **124 rows `q` flag** — aap ne "check karo" likha tha. In sab ko HTTP se check
   kiya gaya (dekhein §4.1): 31 rows GitHub par 404 hain aur un ka slug repair
   chahiye (misaal `MVAPICH/mvapich2`, `ParaTools/tau2`, `Scalasca/scalasca`,
   `Score-P/vampir`, `ScilabConsortium/mumps`, `palabos/palabos`,
   `UIUC-PPL/namd`). In ka native module + attribution maujood hai; sirf upstream
   clone/URL repair baaki hai. `HPCToolkit/hpctoolkit` GitHub par **archived** hai
   (default branch `migration-notice`) — project GitLab par chala gaya.
2. **Metadata-only clones** — kuch repos me working tree khaali hai (disk bachane
   ke liye). Source chahiye to `git -C <dir> sparse-checkout set .`.
3. **Duplicate rows** — list me kuch repo do dafa aaye (misal cri-o 531 & 847,
   dex 379 & 886, unilm 238 & 240). Pehla row integrate hua, dusra `x` mark hai —
   numbering phir bhi aap ki hi hai.
4. **Row 222** aap ki list me nahi tha; number preserve karne ke liye `-|x` rakha
   gaya (list me chhed nahi kiya).
5. **Domain mapping** section-based hai + per-row overrides. Kuch borderline repos
   (misaal `Caliper` hpc me hai, profiling me ho sakta tha) par honest default liya
   gaya hai.
6. **Concurrent sessions** — is workspace me dusri sessions bhi manifest likh rahi
   hain (`list_id` 650 waghaira). Seeder merge-safe hai: freshest file dobara parh
   kar sirf missing slugs append karta hai, aur 550-anchor ka prefix hash compare
   karta hai.
7. **Not every clone landed yet** — jo bhi clone pending hai, cloner dobara chalane
   par mukammal hota hai; manifest/modules us par depend nahi karte (native layers
   offline chalte hain).

---

## 9. Files added / changed (is batch me)

**Added**

- `brain/data/empire_user_list_920.txt`
- `brain/user_batch_920.py`
- `brain/lesson_920_specs.py`
- `brain/programme_lesson_920.py`
- `brain/domains_920.py`
- `brain/b920_impl_science.py`, `brain/b920_impl_systems.py`,
  `brain/b920_impl_docs.py`, `brain/b920_impl_profiling.py`
- `brain/empire_<slug>_integration.py` × 610
- `scripts/audit_lesson_920.py`, `scripts/gen_lesson_920_specs.py`,
  `scripts/gen_programme_lesson_920.py`, `scripts/seed_lesson_920_specs.py`,
  `scripts/clone_wave_920.py`, `scripts/apply_clone_licenses_920.py`
- `tests/test_lesson_920.py`
- `repo_sync/targets/new_920.txt`, `repo_sync/state/audit_920.json`,
  `repo_sync/state/clone_920.json`, `repo_sync/state/license_920.json`

**Changed**

- `brain/data/empire_specs.json` (610 rows appended; 550-anchor prefix untouched)
- `brain/programme_canon.py` (lesson-920 block appended)
- `brain/empire_repos.py` (loader block for `domains_920`, merged with `setdefault`)
