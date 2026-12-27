# CAD/CNC 690-list — native OKTIMAS integration

**Date:** 2026-12-18 UTC  
**List:** `docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt` (Hassan ki 690 repos)  
**Status:** 390/690 present on disk (56.5%), 300 missing

## 1. Kya banaya gaya (files)

| file | kaam |
|---|---|
| `scripts/cad690_engine.py` | single source of truth: list parse, homes, classify, scan, license detect |
| `scripts/cad690_audit.py` | truth audit (JSON + MD), resumable scan cache |
| `scripts/cad690_clone.py` | resumable, disk-safe, parallel clone driver (git shallow -> blob-limit -> tarball) |
| `scripts/build_wave_cad690.py` | generator: wave module + registry merge block (idempotent) |
| `scripts/cad690_register.py` | cards (`brain/data/repo_cards.json`) + queue (`docs/oktimas_repo_queue.json`) update |
| `scripts/cad690_report.py` | ye report (numbers sirf evidence se) |
| `brain/repo_clone_bridge.py` | read-only native engine (info/status/scan/list/read/grep/tree) |
| `brain/wave_repos_cad690.py` | 690 thin tools + 3 master tools (generated) |
| `brain/tool_registry.py` | CAD690 merge block (690+3 tools discoverable) |
| `brain/data/repo_cards_cad690.json` | 690 repo cards (sidecar — master `repo_cards.json` par doosre sessions bhi likhte hain, is liye sidecar authoritative hai; `--merge-cards` se master me merge hota hai) |
| `tests/test_wave_cad690.py` | 20 tests: list integrity, table match, registry, bridge safety, master tool |

## 2. Coverage (asli numbers)

| metric | value |
|---|---|
| total rows | 690 |
| present on disk | 390 |
| - git clone (.git ke sath) | 339 |
| - source tree bina .git | 51 |
| - refs-only git (no checkout) | 303 |
| missing | 300 |
| registered tools | 693 |
| cloud git bundles (portable, restore-ready) | 1 |

Clone attempts (driver state): `cloned`=242, `dead_url`=7, `failed`=209, `space_blocked`=232

## 3. Licenses (present repos)

| class | count |
|---|---|
| permissive (MIT/Apache/BSD/ISC/MPL...) | 42 |
| copyleft (GPL/LGPL/AGPL) — adapter-only, no code vendored | 17 |
| unknown / no LICENSE file | 331 |

Detail: `no_license_file`=330, `MIT`=24, `Apache-2.0`=13, `AGPL-3.0`=8, `LGPL-2.1`=4, `GPL-3.0`=3, `BSD-2-Clause`=3, `CC0-1.0`=2, `GPL-2.0`=1, `LGPL-3.0`=1, `unrecognised`=1

**License policy (implemented):** koi upstream source OKTIMAS ke apne code me vendor NAHI kiya gaya. Har repo ka original LICENSE file clone ke andar waisa hi hai. Adapter sirf us clone ko READ karta hai (read-only bridge). Copyleft repos par bhi sirf read/inspect hota hai, koi code copy nahi.

**Dependencies:** is integration ne koi naya package add nahi kiya — sab kuch Python standard library (`os`, `re`, `json`, `subprocess`, `tarfile`, `urllib`) par chalta hai. Is liye `requirements.txt` / `requirements.lock.txt` me koi change nahi hua (version conflict = zero).

## 4. Hassan ke "(check karo)" rows

| # | repo | status | license |
|---|---|---|---|
| 12 | `boltsparts__bolts` | MISSING | unknown |
| 45 | `solidcode__solidpython` | SOURCE_NO_GIT | no_license_file |
| 85 | `arrowhead-f__core-java-spring` | MISSING | unknown |
| 87 | `eclipse__tahu` | MISSING | unknown |
| 106 | `uncomtrade__comtradeapicall` | SOURCE_NO_GIT | MIT |
| 107 | `pytmd__pytmd` | SOURCE_NO_GIT | MIT |
| 113 | `myroms__roms` | SOURCE_NO_GIT | MIT |
| 114 | `deltares__delft3d` | MISSING | unknown |
| 359 | `islamic-network__api.aladhan.com` | MISSING | unknown |
| 447 | `modflow-org__modflow6` | SOURCE_NO_GIT | CC0-1.0 |

## 5. Kaise use karein (agent tools)

```text
repo690              op=list|search|coverage|spec|info|status|scan|read|grep|tree|bundle
repo690_coverage     kitni repos disk par present hain (live)
repo690_spec         poora 690-row table (n/name/slug/url/license/status)
repo690_<n>_<name>   us ek repo ka tool (same ops, slug fixed)
```

Examples (agent call):

```python
tool('repo690', op='search', query='cadquery')
tool('repo690', op='info', slug='1')          # CadQuery
tool('repo690', op='grep', slug='cadquery__cadquery', pattern='Workplane', ext='py')
tool('repo690_coverage')
```

Safety: bridge read-only hai — koi network, koi LLM call, koi write, koi code execution nahi. Clone ke bahar path (`../..`) block hai.

## 5b. Cloud bundle layer (2026-12-16)

Cloud mounts (Google Drive via rclone) par git seedha nahi chalta, is liye
har repo ka **portable git bundle** banta hai:

1. scratch (F: USB) par poora shallow clone
2. git bundle create <cloud>\<slug>.bundle --all (ek hi file)
3. git bundle verify + sha256; phir scratch delete
4. restore: git clone <slug>.bundle <dir>

State: rain/data/cad690_bundles.json; driver:
python scripts/cad690_bundle_pass.py --workers 3 --max-bundle-mb 25.
Bare partial bundles restore par fail hote hain (verified), is liye poora
clone bundle hota hai; 25MB se bare bundle cloud par nahi jate (upload speed).

## 6. Limitations (sach)

1. Ye **clone + native read-layer** hai: 690 heterogeneous repos (C++, Rust, ROS, JS, datasets) ko ek hi session me deep per-repo API me convert karna mumkin nahi. Har repo ke andar ka asli code clone me mojood hai aur agent usay read/grep/scan kar sakta hai.
2. Clone network-bound hai — is waqt machine par kai doosre agent sessions saath saath GitHub se clone kar rahe hain, is liye throughput slow hai. Driver resumable hai: dobara chalane par wahin se chalta hai.
3. Disk: D: bhara hua hai (doosre sessions ne bhara), C: bhi ~0.3 GB par hai — is liye naye clones **F: USB (removable, FAT32)** par ja rahe hain. Driver removable drives khud detect karta hai; USB nikalne ya letter badalne par bhi resumable rehta hai. Har root par portable `_CAD690_MANIFEST.csv` banti hai (n/slug/url/size/license/path) — USB utha kar le jane par poora record sath chalta hai.
4. **SOURCE_NO_GIT ka matlab:** kuch clones ke `.git` folders parallel maintenance ne strip kar diye (D: par jagah khaali karne ke liye, 2026-12-10 ~20:00). Source tree poora mojood hai aur read/scan/grep chalta hai — sirf git history/`HEAD` nahi. Chaho to baad me `git init && git fetch --depth 1` se restore ho sakta hai.
5. Jahan repo ke andar LICENSE file nahi hai (`unknown`), wahan license verify nahi hua — aise repos par sirf read/inspect, koi redistribution nahi.

## 7. Aage kya (next steps)

- `python scripts/cad690_clone.py --workers 4 --timeout 480 --retry-failed` dobara chalao (resumable) jab tak missing count 0 na ho.
- Har naye clone ke baad `python scripts/cad690_audit.py` + `python scripts/build_wave_cad690.py` + `python scripts/cad690_register.py` — licenses/status automatically refresh.
- Jo repos 404 nikle un ke canonical URL resolve karke list me update karna.

## 8. Dead URLs

- `ai4bharat__indicbart`
- `islamic-network__api.aladhan.com`
- `openloyalty__openloyalty`
- `radiusdesk__radiusdesk`
- `scikit-fem__scikit-fem`
- `webis-de__resiliparse`
- `zolko-123__freecad_assembly4`

---

Attribution: har upstream repo ka naam, URL, HEAD commit aur license us ke card (`brain/data/repo_cards.json`) aur clone ke andar mojood hai. OKTIMAS sirf adapter/bridge hai; upstream credits unhi ke paas hain.
