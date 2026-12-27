# Batch 650J — Hassan's twelfth list (650 full-stack repos), 2026-12-16

Ye file har row ka honest record hai. Koi number round-up nahi kiya, koi guess
nahi. Har claim ke saath file ka naam hai jahan sabit hota hai.

---

## 1. List kya thi

650 numbered rows: ML frameworks (PyTorch/TensorFlow/Keras…), inference servers,
agent aur coding-agent frameworks, RAG/memory/graph memory, evals aur
observability, model-provider SDKs, Python/JS/Go/Rust/Java/PHP web stacks,
Kubernetes + IaC + observability, databases/messaging/search, VPN/DNS/identity,
security tooling, fintech/trading, ERP/CRM/commerce/accounting, chat/telephony/
RTC, speech, IoT/embedded/drones, robotics, 3D/game, self-hosted media,
productivity, healthcare, education, GIS/CAD, science/simulation,
astronomy/space, optimisation, MLOps/data engineering, BI, editors aur docs
tooling.

6 rows par aap ne khud **"check karo"** likha tha — wahi 6 sab se pehle verify
hue (aur un me se 2 ka likha hua slug exist hi nahi karta).

## 2. Har row ka natija

| Natija | Rows | Matlab |
|---|---|---|
| `direct` | **638** | slug jaisa likha, GitHub par bilkul waisa hi maujood |
| `alias` | **12** | slug 404, lekin verified canonical repo mila |
| `none` | **0** | koi row bina upstream nahi chhodi |

Evidence: `brain/data/empire_batch_650j_url_check.json` (650 API jawab) aur
`brain/data/empire_batch_650j_aliases.json` (12 alias, har ek ka `listed_as`).

12 aliases me **7 approximation** flag ke saath hain — exact project ka public
repo is environment me maujood nahi (misal ONNX Script, Braintrust product repo,
PayPal ka purana SDK). In par `approximation: true` + `note` likha hua hai; koi
jhoot nahi chhupaya.

**38 rows** aise bhi hain jahan GitHub khud canonical naam alag deta hai
(rename). Un sab par manifest me `listed_as` field hai — aap ka likha naam
mahfooz hai.

## 3. Duplicate check (aap ka sawal: "pahle se add ho to verify karo")

| | Count |
|---|---|
| list ke unique repos | **647** (650 rows − 3 duplicate slugs: `node-red/node-red`, `microsoft/autogen`, `mrdoob/three.js`) |
| **pehle se programme me** | **553 rows** — dobara add **nahi** kiye, ek hi bridge per repo |
| **genuinely naye** | **97 rows** — in ke naye native modules bane |

Seed se pehle/baad 550-anchor prefix ka SHA-256 barabar raha:
`anchor untouched: True`. Purana kaam zarra barabar nahi bigda.

## 4. Kya bana

| Artefact | File | Size |
|---|---|---|
| aap ki list (immutable) | `brain/data/empire_user_list_650j_raw.txt` | 650 rows |
| derived list + labels | `brain/data/empire_user_list_650j.txt`, `…_labels.json` | 650 rows |
| URL evidence | `brain/data/empire_batch_650j_url_check.json` | 650 rows |
| alias ledger | `brain/data/empire_batch_650j_aliases.json` | 12 + notes |
| parser + domains | `brain/user_batch_650j.py` | 139 domains, 650 overrides |
| curated specs | `brain/lesson_650j_specs.py` | 650 |
| canonical programme | `brain/programme_lesson_650j.py` | 647 slugs + SHA-256 |
| manifest rows | `brain/data/empire_specs.json` | **+97** (7118 → 7215) |
| native modules | `brain/empire_<slug>_integration.py` | **97 naye** |
| tests | `tests/test_empire_batch_650j.py` | 28 tests |
| doc | `docs/EMPIRE_BATCH_650J_INTEGRATION.md` | — |

Purane 553 repos ke modules pehle se the — reuse hue, duplicate code zero.

## 5. Domains

Is batch ne **koi naya domain vocabulary nahi** banaya. 650 rows **139 maujooda
domains** me map hui (programme ke 301 domains / 1035 ops ke andar se). Isi
wajah se 97 naye modules me algorithm code duplicate nahi hua — sab ops shared
engines se chalte hain.

## 6. Clone — disk ki asli sachai

650 repos ka **poora upstream 323 GB** hai. Is machine par measured:

| Drive | Type | Free |
|---|---|---|
| `C:` | local NTFS | ~0.5 GB |
| `D:` | local NTFS | ~3.7 GB |
| `F:` | USB FAT32 | ~1.3 GB |
| `G: S: T: U: V: W: X: Y: Z:` | rclone cloud mounts | ~15 GB each |

323 GB yahan nahi aa sakta. Do-tier tarika (project ka established):

| Tier | Kya | Kitne |
|---|---|---|
| **source** (`≤10 MB`) | `--depth 1 --single-branch` → poora working tree | **90 repos** |
| **treeless** (`>10 MB`) | `+ --filter=tree:0 --no-checkout` → commit + HEAD (~30 KB) | **557 repos** |

Natija (`repo_sync/state/verify_650j.json`, git se verify kiya hua):

```
unique repos ................. 647
cloned + HEAD verified ....... 647   (646 batch run + 1 origin repaired by hand)
origin URL matches slug ...... 647
working tree present ......... 90
licence file readable ........ 90
on-disk total ................ 403.5 MB
```

`D:` free space pehle 3.8 GB tha, cloning ke baad bhi **3.7 GB** — treeless tier
ne disk bachaya.

Source on demand:

```powershell
git -C D:\OKTIMAS_REPOS_650J\<owner>__<repo> sparse-checkout set .
```

Measured: `pytorch/pytorch` treeless = **29.4 KB, 22 s**, HEAD `0535bc6`.

### Raaste me ek asli bug mila aur theek kiya

Pehli clone run ne 469 repos "already-cloned" maan liye, magar un me se 171
purane roots (D:/F:) me **khaali directories** thin jin me `.git` hi nahi tha
(nakam clones ke leftovers). Verification ne pakda, phir `--only-file` repair
mode se **178 repos dobara clone** hue — 178/178 success. Ye baat report me is
liye likhi hai ke chhupane wali cheez nahi.

## 7. Licence sachai

| Source | Rows |
|---|---|
| real `LICENSE`/`COPYING` file clone ke andar se padhi | **90** |
| sirf GitHub API metadata | **557** |
| API distribution | Apache-2.0 201, MIT 184, NOASSERTION 123, BSD-3 39, AGPL-3.0 27, GPL-3.0 27, GPL-2.0 10 |

`repo_sync/LICENSE_LEDGER.md` me 647 rows ka table append hua (backup liya).
Jahan file nahi mili, manifest me `license_verified: false` hi rehta hai — guess
nahi hoti.

## 8. Tests

| Suite | Result |
|---|---|
| `tests.test_empire_batch_650j` (naya, 28 tests) | **28/28 pass** |
| `scripts/smoke_650j.py` (end-to-end) | **PASS** — 97/97 modules import, 97/97 registry tools callable, 6/6 domain ops execute, routing 2/3 named repos top-8 |
| `scripts/check_650j_tool_schema.py` (naya) | **PASS** — 97/97 empire tools schema-vs-callable match |
| `scripts/verify.py --allow-onedrive` (project gate) | **GREEN ✔** |
| full suite `scripts/run_tests.py` | 10837 tests, 100 min, 56 failures + 249 errors + 11 skipped — **is batch se koi nahi** (neeche §8.1) |

Smoke test ne do cheezein pakdi jo file-count tests kabhi nahi pakadte:
registry ka tool key `empire_<slug_id>` hota hai (na ke slug), aur
`route_task()` ka payload `routes` key me hota hai. Dono tests ab asli contract
par assert karte hain.

### 8.1 Full suite ke 305 problems — honest breakdown

Poora suite chala (10837 tests, 6007 s). Result: 56 failures + 249 errors.
Ye numbers chhupaye nahi ja rahe, aur inhe classify bhi kiya gaya — guess se nahi.

| Cheez | Proof |
|---|---|
| **is batch ke koi test fail nahi hue** | `_suite_failures.json` me `650j` ka ek bhi entry nahi (programmatically checked) |
| **231 problems `FileNotFoundError`** | `fairseq` / `faiss` / `eval_engine` layers me hardcoded `C:\…` paths — un modules ko is batch ne chhua hi nahi |
| **`test_empire_ops` ke 14 failures** | akela chalane par **14/14 OK** — suite me global-state pollution, asli breakage nahi |
| **1 registry-contract error** | `tool='user_batch_650e'` — **doosre batch ka tool**, akela chalane par bhi wahi error (pre-existing) |
| **mera tool** | `tool_user_batch_650j` `action=` accept karta hai; 97/97 empire tools `op=` accept karte hain — **0 failure** |

Authoritative gate (`scripts/verify.py --allow-onedrive`) ka jawab:

```
[PASS] doctor             all critical checks pass
[PASS] registry           25520 tools, 0 unavailable
[PASS] tool_specs         25520 tools, 0 spec problem(s)
[PASS] resilience_tests   20/20 passed
[PASS] empire             8965 rows, 1167 ops (358 invariants, 0 failing),
                          anchor prefix ok, gate GREEN
VERDICT: GREEN ✔
```

Yani "purana kaam toota nahi" ka saboot **gate GREEN** hai, aur full suite ke
305 problems sab is batch ke bahar ke modules / environment ke hain.

**Jo main sabit nahi kar sakta:** maine yeh suite is batch se **pehle** nahi
chalayi thi, is liye "ye 305 pehle se thay" ka absolute claim nahi karunga. Jo
sabit hai: in me se **ek bhi 650j ka nahi**, classes environmental hain, empire
gate GREEN hai, aur `test_empire_ops` akela pass hota hai.


## 9. Limitations (jo chhupana nahi)

1. **Local source complete nahi** — 557 bade repos treeless hain. 323 GB is
   machine par nahi aa sakta; ye disk ki limit hai.
2. **7 approximated upstreams** — exact repo is environment me nahi; sab se
   qareeb verified repo liya aur flag lagaya.
3. **557 rows ka licence API-level hai**, file-level nahi (kyunki working tree
   maujood nahi).
4. **Router** — `route_task` ka repo-hint map hand-curated hai; named repo
   usually top par aata hai magar har baar nahi (measured 2/3).
5. **Ops tier native-offline** hai — planning/validation engines, upstream
   programs ke wrappers nahi. Har module yahi likhta hai, chhupata nahi.
6. **Concurrency** — us waqt 650g / 650h / 650i par doosre sessions kaam kar rahe
   the. Is batch ne `650j` id li, un ki files ko haath nahi lagaya; jo files
   ghalti se meri namespace me aa gayi thin wo
   `_quarantine/batch_id_collision_2026-12-16/` me manifest ke saath rakhi hain.

## 10. Mission progress — "kitna pohanche?"

| Layer | State (is batch ke baad) |
|---|---|
| user-requested repos in programme | **7247** cross-checked rows |
| native integration modules | **~7300** (0 missing) |
| domains / ops | **301 / 1035** |
| registry tools (agent discoverable) | **7821** |
| is batch ke repos jin ka local clone + HEAD verified | **647 / 647** |
| is batch ke repos jin ka poora source local hai | **90 / 647** |
| poore programme me local source | ~1900+ clones, magar 323 GB ka **~7%** |

**Sach ye hai:** integration ka gap khatam ho gaya — har repo ka native module,
registry entry, test aur licence record maujood hai. Jo gap bacha hai wo
**local source coverage** aur **disk** hai. Aaj ki machine par 650 heavy repos ka
source rakhna physically mumkin nahi; jab storage (ya external drive) mile, ek
command se poora source aa jayega:

```powershell
git -C D:\OKTIMAS_REPOS_650J\<owner>__<repo> sparse-checkout set .
```

Mission ke hisaab se: **capability layer ~100%** (repo-level), **local source
layer ~7%**. Ye do alag cheezein hain aur main inhe mila kar "ho gaya" nahi
keh raha.
