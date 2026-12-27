# repo911 — Wave 8 Report (2026-12-23, raat)

> Hassan ka hukam: *"ab jo karna hai 1 TB wale folder me karna"*.
> 1 TB TeraBox drive (T:) flicker karti hai (har kuch minute mein unmount/remount),
> is liye is wave ka kaam tha: **1 TB ko primary store banana + flicker-proof
> automation**, aur tarball (full source) ko aur useful banana.

---

## 1. 1 TB drive primary store

- `repo911_tarball_store.py` picker ka order: env override → **`>=500 GB` volume
  (`T:` 1 TB, ~1,020 GB free)** → existing store → 15 GB CloudStore.
- `scripts/repo911_t_watch.py`: 1 TB drive ka wait karta hai (30 s poll), aane par
  tier A → tier B tarball sync chalata hai; drive gayab ho to wapas wait karke
  **resume** karta hai. (T: is stint me 10+ baar unmount/remount hui.)
- `scripts/repo911_backup.py`: poora repo911 deliverable (1,156 files, 3.9 MB) ek
  zip me `T:\OKTIMAS_BACKUPS\` par — sha256 sidecar ke saath, retry ke saath.
  Verified backup: `repo911_backup_20261223_162413.zip` sha256 `ee7c2d08…`.

## 2. Tarball se full-source intelligence (clone ke bagair)

- `tarball_root_files()` / `tarball_file_text()` — archive ka root file list aur
  metadata file **bina extract kiye**.
- Capabilities: tarball wale repos ko ab ecosystem + install hint milta hai
  (`buildable` 73 → **78**: #66 `requires-python`, #31 Go, #112 pyproject …).
- **Licence evidence from tarball**: `tarball_license_text()` +
  `classify_license_text()` repo ke apne LICENSE file ke shabdon se SPDX classify
  karta hai (MIT/Apache/GPL/AGPL/LGPL/MPL/BSD/ISC/Unlicense/CC/Zlib/BSL); jo
  samajh na aaye wo `""` — guess nahi.
  **3 NOASSERTION repos upgrade hue** (METADATA-ONLY 222 → **219**, ADAPTER-OK
  683 → **686**).
- Gateway me naya action **`tarball`** (per-repo: present/bytes/root_files; fleet:
  ledger vs present).

## 3. Clone map / phantom fix (is hafte ka pehla kaam)

- Stale CLONEMAP: 62 phantom (F: unmounted) + 53 stale (D: deleted) entries.
  Ab `_index()` unmounted roots drop karta hai aur fast local disk (D: 0.01 s)
  par live listing se intersect karta hai. Result: **355 real clones, 0 phantom**.
- `repo911_clone_scan.py` listdir-only (165 s → 0.0 s), 3,079 clones map.

## 4. Verification (is stint me)

| check | natija |
|---|---|
| `scripts/verify.py --allow-onedrive` | **GREEN** — 29,453 tools, 0 unavailable, 0 spec problems, resilience 20/20, empire 11,425 rows gate GREEN |
| `repo911` suite | **800 tests OK** |
| CI gate | **OK** — 911/911 adapters, all shared-core, registry wired |
| tarball tests | 9/9 OK (fake tar, junk, root files, license text, gateway) |
| tool_index tests | 20/20 OK |

## 5. Numbers ab (measured)

| metric | value |
|---|---|
| adapters | 911/911 shared-core |
| clones (real) | **355** |
| knowledge index | **841** repos · 66k entries |
| documented (prose) | 63 |
| capability: index/documented/buildable/tarball | 841 / 63 / **78** / ~130+ present |
| licences | 686 ADAPTER-OK · 219 METADATA-ONLY · 6 N/A |
| upstream-gone | 6 |
| metadata-only | 1 (#813 OneBusAway — root me README hi nahi, API se verify) |
| registry (verify) | 29,453 tools · 0 unavailable |
| tools discovery | `tool_find` + `prompt_tools` + grouping (4.5 MB → 9.6 KB) |

## 6. Baqi (imaandari se)

- **Tier A tarballs**: watcher abhi chal raha hai; T flicker ki wajah se dheema
  (~130/334 processed). Tier B (176, 28.6 GB) abhi shuru nahi hua.
- **Tier C/D** (59.5 GB / 54 GB): 1 TB me fit hain magar download ghanton ka kaam.
- **Clones 355/911** — D: full; cloud par git clone lock-fail.
- **#813 metadata-only** — upstream me README hi nahi.
- **6 upstream-gone** — 404 verified, jaan boojh kar substitute nahi lagaya.
- **Super Guard** monitor mode; safety review queue `docs/TOOL_SAFETY_AUDIT.md` me.
