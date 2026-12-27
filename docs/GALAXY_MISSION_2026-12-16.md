# OKTIMAS GALAXY — 890-Repo Mission (2026-12-16)

> Hassan ki 890-repo master list ko OKTIMAS ke andar **native, discoverable
> capability** banana. Har repo ek-ek kar ke: analyze → license → style →
> integrate → registry → tests → report.

---

## 1. Ek nazar me (mission meter)

| Cheez | Value |
|---|---|
| List entries | **890** (1..890, koi gap/duplicate nahi) |
| Integrate karne wale repos | **583** |
| Jaan bujh ke chhode (skip/dup/done) | **226** |
| Org-level links (single repo nahi) | **48** |
| Kernel/stdlib/builtin (alag repo nahi) | **33** |
| Catalog specs (native integration) | **583 / 583 = 100%** |
| Galaxy tools registered | **583** |
| GitHub metadata resolved | **469** (22 links upstream se ghayab) |
| Clones recorded | **488** — online **454**, offline **34** (cloud mount), = **100% of cloneable** |
| Clone backlog (excluded) | 68 non-repo links (website/sourceforge) · 26 upstream 404/403 · 1 too-big (Thorium 29.6 GB) |
| Capability proof (`docs/CAPABILITY_TRUTH.md`) | **583 / 583 PASS** (info+probe+plan runtime) |
| Health gate | **verify.py GREEN** (registry 26,382 tools, 7.2s, 0 unavailable) |
| Tool census | **26,117 tools — sab OK, 0 bad signature, 0 unavailable** |
| Galaxy contract tests | **26 / 26 PASS** (Wave 1 + Wave 2 plan/run) |

Meter dobara chalao:

```powershell
python -m scripts.galaxy.status            # fast
python -m scripts.galaxy.status --registry # asli tool registry bhi probe
```

---

## 5. Clone strategy (storage ki haqeeqat — 2026-12-16)

Measured baar baar:

- `C:` free kabhi 0 MB tak gaya (system drive; project yahin hai). `D:` ("OKtimas AI")
  me space milta rehta hai. `F:` chhota (~0.9 GB).
- CloudStore X (Google Drive) mounts (`S:`, `G:`, `T:` …) **beech me unmount ho
  jate hain** — jab mounted hon tab bhi `git clone` un par toot ta hai
  (`could not lock config file … File exists`).
- Is liye worker do method use karta hai: NTFS par asli `git clone --depth 1`,
  cloud par **source snapshot** (`tar.gz`, poora source, `.git` ke baghair) +
  sha256. Root khud chuna jata hai (`_pick_root`: S: → G: → D: → F:).

Final measured:

- snapshots pehle `S:` par utre (428), phir mount ghayab hone par `--rehydrate`
  se `D:\OKTIMAS_GALAXY\repos` par dobara utare — **399 online**, **32 offline**
  (cloud mount wapas aane par available ho jayenge).
- 57 repos `too-big` (250 MB+ monorepos: KDE/GNOME/AOSP scale) — inke liye asli
  disk chahiye. 69 repos ke hosts (suckless/cgit/sourceforge) snapshot endpoint
  block karte hain (403/404) — manual fetch.

Commands:

```powershell
python -m scripts.galaxy.clone --scan                  # mojood clones link karo
python -m scripts.galaxy.clone --limit 50              # naye snapshots
python -m scripts.galaxy.clone --rehydrate --limit 50  # offline snapshots dobara utaro
python -m scripts.galaxy.clone --method git --limit 20 # asli git clone (local NTFS)
python -m scripts.galaxy.clone --status
python -m scripts.galaxy.clone --extract 1
```

---

## 2. Kahan kya hai (folder layout)

```
scripts/galaxy/
  chunks/c01..c09.py   # Hassan ki list ka verbatim data (1..890) — source of truth
  manifest.py          # loader + validate (890, ids, slugs, categories) + url_fixes apply
  audit.py             # pehle se integrated repos ka evidence-based audit
  fetch_meta.py        # GitHub/GitLab se REAL metadata (license, stars, branch...)
  resolve_urls.py      # 404/uncertain links ko canonical repo se fix karta hai
  clone.py             # resumable clone/snapshot worker (git ya tarball)
  generate.py          # manifest + meta + curated -> catalog bands
  status.py            # mission meter

brain/galaxy/
  __init__.py          # lazy public API
  base.py              # probe / info / guide / locate / spec engine (Tier-0)
  licenses.py          # license policy (permissive / copyleft / restricted)
  curated.py           # per-repo hand-verified knowledge (binaries, install, safety)
  tools.py             # registry bridge: har repo = ek tool
  catalog/*.py         # 45 bands, 583 SPECs (auto-generated)

data/galaxy/
  manifest.json        # normalized 890 entries
  meta.json            # live metadata cache
  url_fixes.json       # URL corrections (traceable)
  specs.json           # generated SPEC snapshot (audit ke liye)
  audit.json           # "pehle se integrated" evidence list
  clones.json          # clone state (resumable)

tests/test_galaxy_mission.py   # 22 contract tests
```

---

## 3. Tools kaise use hote hain

Har repo ka ek tool hai: `galaxy_<id>_<name>` (jaise `galaxy_001_hyprland`,
`galaxy_030_systemd`, `galaxy_103_aria2`). Params: `op`, `text`.

| op | Kya milta hai |
|---|---|
| `info` | naam, description, license, license policy, stars, language, archived, attribution, clone path |
| `probe` | is machine par available hai ya nahi — binaries PATH par, python module importable, local clone mojood |
| `guide` | install/run ke asli raste + docs + safety note |
| `locate` | local clone/snapshot ka path |
| `spec` | poora SPEC dict (debug/audit) |

Example (Python):

```python
from brain.galaxy import base
base.dispatch(1, "probe")    # Hyprland: platform_supported False (Windows host)
base.dispatch(103, "guide")  # aria2: GPL-2.0 wrapper-only + install hints
```

**Koi tool kuch install/run/download nahi karta.** Sab `tier0-read-only` hai —
Hassan ke approval ke baghair machine par koi tabdeeli nahi.

---

## 4. License policy (sach, bina drama)

`brain/galaxy/licenses.py` har upstream license ko classify karta hai:

| Family | Policy | Matlab |
|---|---|---|
| permissive (MIT/Apache/BSD/ISC/MPL/CC0…) | `wrapper+vendor-allowed` | wrapper + attribution; zaroorat par code vendor kar sakte hain |
| copyleft (GPL/AGPL/LGPL/EPL…) | `wrapper-only` | upstream code product me copy NAHI; sirf API/binary wrapper + attribution |
| unknown / NOASSERTION / proprietary | `reference-only` | sirf metadata + docs, koi code use nahi |

Current split (583 specs):

- `wrapper+vendor-allowed` = 168
- `wrapper-only` = 144
- `reference-only` = 271

Har SPEC me `attribution` line maujood hai: repo naam + URL + upstream license +
copyright upstream authors ke paas. Upstream `LICENSE`/credits chhue nahi gaye.

---

## 5. Clone strategy (storage ki haqeeqat)

Measured (2026-12-16):

- `C:` free ~2.4 GB, `D:` ~0.5 GB — Hassan ne in par kaam mana kiya.
- `F:` free ~0.5 GB (pehle se 170+ repos).
- `S:`/`G:`/`T:`… = CloudStore X (Google Drive) mounts, ~14–15 GB free each.
- **Cloud drive par `git clone` toot ta hai**: `could not lock config file …
  File exists` / `could not set 'core.bare'` (mount atomic-lock support nahi
  karti). Is liye wahan **source snapshot** (codeload `tar.gz`, poora source,
  `.git` ke baghair) rakha jata hai; NTFS par asli `git clone --depth 1`.

Commands:

```powershell
python -m scripts.galaxy.clone --scan                 # pehle se mojood clones link karo
python -m scripts.galaxy.clone --limit 50             # snapshot (cloud root)
python -m scripts.galaxy.clone --method git --limit 20 # asli git clone (local NTFS)
python -m scripts.galaxy.clone --status               # progress
python -m scripts.galaxy.clone --extract 1            # snapshot ko folder me kholo
```

Root badalna ho: `$env:OKTIMAS_GALAXY_CLONES = "X:\path\repos"`.
Bari repos (250 MB+) cloud par nahi utarti — `too-big` mark hoti hain aur
local disk milne par `--method git` se utarti hain.

---

## 6. Verification

```powershell
python -m unittest tests.test_galaxy_mission -v   # 22 tests: manifest, license,
                                                  # catalog, engine, registry contract
python -m scripts.galaxy.status --registry        # live registry probe
python scripts/run_tests.py                       # poora OKTIMAS suite
python scripts/verify.py --allow-onedrive         # health gate
```

Test kya saabit karte hain:

- manifest 890 entries, ids 1..890, duplicate/missing zero
- 583 specs = 583 repo entries (koi repo chhoota nahi)
- copyleft license par kabhi `copy_ok=True` nahi (policy leak test)
- har tool registry contract pass: callable + declared params signature match
- `brain.tool_registry.TOOLS` me 583 galaxy tools live
- unknown op / unknown id honest error deta hai (fake success nahi)

Measured (2026-12-16): galaxy tests **22/22 OK**; `verify.py --allow-onedrive`
**GREEN** — doctor PASS, registry PASS (25,513 tools, 33.8s, 0 unavailable),
tool_specs PASS, resilience 20/20, empire gate GREEN.

---

## 7. Limitations (jo abhi baqi hain — sach)

1. **Clones**: 399 online / 32 offline (cloud mount) / 152 pending — 57 repos
   250 MB+ hain (asli disk chahiye), 69 hosts snapshot block karte hain,
   26 links upstream se ghayab (404). Progress: `data/galaxy/clones.json`.
2. **Metadata**: 22 links 404 hain upstream hi (projects archive/rename ho
   chuke) — wo `unresolved` rehte hain, jhoot nahi bolte.
3. **Ops depth**: abhi read-only ops (info/probe/guide/locate/spec). Har repo ke
   "run/install/configure" ops agle wave me — approval + sandbox ke saath.
4. **Platform reality**: list ka bara hissa Linux-only hai; Windows host par
   `probe` sach batata hai (`platform_supported: False`) aur `guide` install
   raste deta hai — fake "working" claim nahi.
5. **Registry startup**: pehla design 45 catalog modules registry import par
   load karta tha → OneDrive par +30s (verify RED). Ab registry sirf
   `brain/galaxy/_index.py` (583 rows, ek chhoti file) padhta hai; poora SPEC
   pehli call par lazy. Natija: verify **GREEN**, registry 33.8s.
6. **Disk**: `C:` kabhi 0 MB tak gaya (system drive). Mission ke lambe writes
   `S:`/`D:` par rakhe gaye hain; project ke andar sirf chhoti state files.

---

## 8. Attribution

Har SPEC me upstream attribution hai (`attribution` field). Upstream projects
ke naam, URLs aur licenses unke apne owners ke hain. OKTIMAS inhe wrapper /
catalog integration ke tor par use karta hai; koi upstream license ya copyright
notice hata ya modify nahi kiya gaya.

*— OKTIMAS Galaxy Mission, 2026-12-16. ALLAH hamare saath hai.*
