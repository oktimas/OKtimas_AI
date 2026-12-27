# Programme-wide licence file-proof pass — 2026-12-10

**Kya tha:** manifest ke 6,121 rows me se 5,351 rows ka licence `license_source`
unset tha — matlab licence GitHub ke *summary* se aaya tha, asli file se nahi.
Naya contract (batch 650c me pin hua) kehta hai: **`license_verified: True` sirf
tab jab licence kisi asli file se parhi gayi ho.**

**Kya kiya:** `scripts/licence_file_proof.py` — har row ke liye LICENSE /
LICENSE.md / LICENSE.txt / LICENSE.rst / COPYING / COPYING.md / LICENCE /
LICENSE-MIT / LICENSE-APACHE raw.githubusercontent.com par `HEAD` ref se parhi
gayi (branch naam ki zaroorat nahi), phir audited classifier
(`brain/license_detect.py`) se SPDX nikala gaya. Ledger:
`brain/data/empire_licence_proof.json` — har row ke sath **evidence URL**.

## Result (measured)

| | pehle | ab |
|---|---|---|
| Manifest rows | 6,121 | 6,162 |
| Verified licences | 3,628 (67.9%) | **5,082 (83.0%)** |
| File se proven | 288 (sirf 650c) | **5,082** |
| `api-metadata` (summary only, verified nahi) | 454 | 0 |
| `none` (koi licence file nahi) | 28 | 1,036 |
| `unverified-host` (GitLab/other) | 0 | 3 |

**5,820 rows ka fetch pass: 4,784 naye file-proof** (baqi 1,036 ke repo me LICENSE
file hi nahi hai — unhe verified nahi kaha gaya).

## Rules jo follow hue
* Guess kabhi nahi — file nahi mili to `none`, verified False.
* Non-GitHub host (GitLab) par raw file nahi hoti → `unverified-host`, dawa nahi.
* Idempotent + resumable: pehle se `file` wali rows chhui nahi jatin.
* Manifest write se pehle dobara parha jata hai, is liye doosre session ke rows
  girte nahi (lost update se bachao).

## Use
```
python scripts/licence_file_proof.py --verify          # sirf ginno
python scripts/licence_file_proof.py --limit 20        # test batch
python scripts/licence_file_proof.py --workers 10      # poora programme
```

## Baqi kaam (honest)
* 1,036 rows: upstream me LICENSE file nahi — inka licence legally unresolved hai;
  upstream code copy karna in par **mana** hai jab tak insaan decide na kare.
* 3 rows: GitLab par hain — unka licence manually dekhna hoga.
* `license_verified` ka matlab ab sakht hai: sirf file proof. Purani batches ke
  docs/jhoote numbers is naye standard par update hone chahiye.

---

## Update 2026-12-16 (resume) — naye lists ka pass

5 din me programme barha (6,121 → **6,687 rows**: 650d 484, 650e 184, 650F 525,
161_852 574). Un naye rows ka licence dobara file se parha gaya.

| | 12-10 | 12-16 |
|---|---|---|
| Manifest rows | 6,162 | **6,687** |
| Verified (file proof) | 5,082 (83.0%) | **5,527 (82.7%)** |
| `none` (LICENSE file hi nahi) | 1,036 | **1,157** |
| `unverified-host` (GitLab) | 3 | 3 |
| **`unset` (koi source nahi)** | 525 | **0** |

**1,602 rows ka pass: 445 naye file-proof.** Ab har row ka `license_source`
deterministic hai — `file` / `none` / `unverified-host`; koi row "pata nahi"
wale bhol me nahi.

Chalane ka command (yaad rakho):
```
python scripts/licence_file_proof.py --workers 8
```

---

## Update 2026-12-16 (shaam) — race-proof licence truth

Doosre agents lagataar naye rows daal rahe the (6,687 → **8,965 rows**), aur har
seeding wave verified facts ko `unset` se overwrite kar deti thi — mera write
1 second me gir jata tha.

**Do hal lagaye:**

1. **`--apply-only` heal mode** — ledger se manifest ko network ke baghair apply
   karta hai (~2s). Seeding wave ke baad ek command chalao, facts wapas.
2. **Read-time overlay** (`brain/empire_repos.py::_overlay_licence_facts`) —
   `specs()` jab bhi rows parhta hai, ledger ke proven facts overlay kar deta
   hai. Is liye manifest me jo bhi likha ho, **agent aur tools ko hamesha sahi
   licence dikhta hai**. Band karna ho: `OKTIMAS_NO_LICENCE_OVERLAY=1`.

| | |
|---|---|
| Manifest rows | 8,965 |
| Runtime `unset` | **0** (overlay ke baad) |
| Verified (file/clone proof) | **7,422 (82.8%)** |
| `none` (LICENSE file hi nahi) | 1,507 |
| `unverified-host` (GitLab) | 3 |

Heal command:
```
python scripts/licence_file_proof.py --apply-only     # network ke baghair
```

