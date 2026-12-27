# List #650F — integration record (Hassan's frameworks batch, 2026-12-10)

Ye document 650-row frameworks list (Spatie/Laravel, Django, Flask/FastAPI,
NestJS, Go, Rust, JVM/Kotlin, Python data/ML, databases, k8s, security,
payments/ERP, BaaS, e-commerce) ko OKTIMAS me native banane ka **measured**
record hai.

ID **650F** is liye hai kyunke is workspace me pehle se chaar 650-row lists
maujood hain (650, 650b, 650c, 650d, 650e). Row numbers bilkul Hassan ki hain.

---

## 1. Source of truth

| File | Kya hai |
|---|---|
| `brain/data/empire_user_list_650f.txt` | 650 numbered rows (never renumbered) |
| `brain/user_batch_650f.py` | parser + section→domain mapping + `status()/missing()` |
| `brain/lesson_650f_specs.py` | har row ka `(domain, summary)` — generated |
| `brain/programme_lesson_650f.py` | canon slugs + SHA-256 — generated |
| `tests/test_lesson_650f.py` | 16 tests (list/specs/manifest/canon/modules/ops/registry) |
| `repo_sync/targets/new_650f.txt` | clone/snapshot wave (650 rows) |
| `repo_sync/state/http_check_650f.json` | upstream verification per row |

---

## 2. Coverage (measured)

```
rows in the list ................. 650
already integrated earlier ....... 125
newly seeded by this batch ....... 525
manifest rows after seeding ...... 6687   (anchor 550 untouched — hash checked)
canon slugs ...................... 6687
```

Status gate (`brain.user_batch_650f.status()`): **650/650 in manifest, 0 missing**.

---

## 3. Upstream verification (HTTP HEAD, 2026-12-15)

```
checked ... 650
ok ........ 406   (manifest link_status ok; redirects ke baad)
redirect ...  33   (rename/move — canonical URL manifest me save ho gaya)
missing ....  86   (GitHub 404 — in ka koi upstream nahi)
```

Licence truth: disk par maujood source se **411 rows ka licence verified** hua
(asli `LICENSE`/`COPYING` file ke signature-phrase match se — guess nahi).
Baaki rows honest `unverified` hain kyunke un ka source abhi disk par nahi aaya.

86 missing ki wajah — list me do tarah ki entries hain:

1. **Monorepo sub-paths** — `tokio-rs/tokio-util`, `tokio-rs/axum-extra`,
   `clap-rs/clap_complete` alag repos nahi, bade repo ke andar hain.
2. **Placeholder "*-extra" rows** — misaal `frappe/erpnext-extra`,
   `chatwoot/chatwoot-extra`, `ydataai/ydata-profiling-extra` — in ka koi
   upstream maujood nahi. In ka module + attribution maujood hai, magar
   `link_status: "missing"` hi rehta hai — jhoota ok nahi.

In sab ka native module + memory namespace + registry tool bana hua hai, is liye
agent inhe offline use kar sakta hai; sirf upstream clone nahi hoga.

---

## 4. Kya add hua

| Cheez | Number |
|---|---|
| Manifest rows (`list_id: "650F"`) | 525 |
| Canon slugs | +650 |
| Native modules `brain/empire_<slug>_integration.py` | 525 |
| Naye domains | 0 (maujooda 289 domains kaafi thay) |
| Tests | 16 (all pass) |

Domains distribution (top): self-hosting 91, web-framework 90, database 69,
messaging 37, security-ops 22, payments-ledger 18, test-automation 18,
dfir-forensics 18, workflow-orchestration 12, kubernetes 12.

Koi naya house implementation is batch me zaroori nahi hua: har repo maujooda
domain ke real ops par chalta hai (`run_op(spec, op)` — verdict ke saath).

---

## 5. Clone / source status

Root: **`G:\OKTIMAS_REPOS`** (C: 2.19 GB aur D: 2.56 GB free hain — unhe chhua
nahi; F: bhi 0.48 GB par bhar gaya tha, is liye G: chuna).

```powershell
# HTTPS source snapshot (git protocol is machine par timeout deta hai)
python scripts/snapshot_wave_920.py --wave repo_sync/targets/new_650f.txt `
    --dest G:\OKTIMAS_REPOS --workers 3 --cap-mb 120 --floor-gb 2
```

- har snapshot ke andar `.oktimas_source_snapshot.json` (url, branch, bytes,
  fetched_at) hota hai — usay git commit pin nahi kaha jata
- `git clone` wala rasta bhi maujood hai (`scripts/clone_wave_920.py --wave ... --dest G:\OKTIMAS_REPOS`)
- machine state: `repo_sync/state/snapshot_920.json`

---

## 6. Commands

```powershell
python scripts/gen_lesson_650f.py                 # specs + programme regenerate
python scripts/seed_lesson_650f_specs.py --dry-run # merge-safe seed preview
python scripts/verify_list_http.py --module brain.user_batch_650f `
    --out repo_sync/state/http_check_650f.json --workers 8
python -m unittest tests.test_lesson_650f -v
```

---

## 7. Limitations (honest)

1. 86 rows ka upstream GitHub par nahi (sub-path ya placeholder) — module hai,
   clone nahi hoga.
2. 73 rows `q` flag (aap ne "check karo" likha) — in ki verification upar wali
   HTTP report me hai.
3. Cloning is machine par network-bound hai; snapshot resumable hai.
4. Manifest par dusri sessions bhi likhti hain; seeder merge-safe hai (freshest
   file dobara parh kar sirf missing slugs append, anchor hash compare).
