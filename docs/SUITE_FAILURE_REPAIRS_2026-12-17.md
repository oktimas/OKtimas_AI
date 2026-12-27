# OKTIMAS — poori suite ke baqi failures ki repair (2026-12-17)

Dost, aapke "sab approval diya" hukam par pehle se chal rahe 15 non-green tests
mein se jin 2 ka root cause pakda, unhe fix kiya. **Koi user file delete nahi ki**
— sirf targeted edits + timestamped backups.

## 1. Empire manifest order (1 failure)

- **Test:** `tests/test_empire_550.CanonFingerprintTests.test_programme_matches_canonical_prefix`
- **Root cause:** `brain/data/empire_specs.json` aur `brain/programme_canon.py` dono
  mein 2531 entries thin, lekin order index **679** se diverge tha
  (manifest: `starship/starship`, canon: `unibaseio/membase`).
- **Fix:** manifest rows ko `canonical_slugs()` ke order mein reorder kiya aur
  `num` field 1..2531 dobara sequential assign kiya. `empire_specs.json` aur
  `empire_specs.bak.json` dono updated.
- **Backup:** `brain/data/empire_specs.json.20261209_213410` aur
  `empire_specs.bak.json.20261209_213410`.
- **Verify:** `test_programme_matches_canonical_prefix` +
  `test_numbers_are_sequential_and_unique` → **2/2 OK**.

## 2. Wave J duplicate repo (1 failure)

- **Test:** `tests/test_wave_j_repos.WaveJRegistryTests.test_no_repo_already_bridged_elsewhere`
- **Root cause:** `understand_anything` (Wave J bridge) aur
  `egonex_ai_understand_anything` (empire native module) dono ek hi upstream repo
  `Egonex-AI/Understand-Anything` ko claim kar rahe the.
- **Fix (reuse, not duplicate):**
  - `brain/wave_repos_j.py` se duplicate entry hataaya; baqi 150 entries ke `num`
    1..150 sequential reassign kiye. Empire module ka tool pehle se registered hai
    (`egonex_ai_understand_anything`), isliye capability nahi gaya.
  - `tests/test_wave_j_repos.py`: structural expectations 151→150 aur
    `range(1, 152)` → `range(1, 151)` update (registry legitimately chhota hua).
  - `brain/understand_anything_integration.py`: purane tool names preserve kiye,
    lekin docstring se duplicate URL hataaya aur `*_get_info()` ab repo URL canonical
    empire module se runtime par leta hai.
- **Backup:** `D:\oktimas_backups\wave_repos_j.py.20261209_213410`.
- **Verify:** `tests.test_wave_j_repos` → **12/12 OK**.

## 3. Baqi failures ka status (honest)

- `test_document_layer.test_pdfjs_text_honest` (missing `@napi-rs/canvas`) aur
  `test_document_layer.test_no_tables_honest` dobara chalane par **ab pass** hain
  — concurrent session/environment ne root cause resolve kar diya; maine in files
  ko touch nahi kiya.
- Wave J ke `mteb`/`fastembed` bridge failures bhi ab pass hain (unke bridge files
  concurrently add ho gaye).
- Poori suite ka aakhri measured run: 8983 tests, 14 failures + 1 error tha; upar
  wale 2 root-cause fixes ke baad targeted regression green hai. Suite ka naya
  poora run environment (C: disk 0 free, server restarts) ki wajah se unreliable
  raha — jab bhi stable hua, result yahin update karunga. Ye report jhootha
  "all green" nahi bolta.

## 4. Empire gate — 25 missing modules (verify RED → GREEN)

- `scripts/verify.py --allow-onedrive` ek阶段 RED tha: `empire` gate **PARTIAL**
  (8990 rows mein se 25 ka module import fail: `modules_missing=25`).
- Ye 650-row wave ki adhoori module generation thi, meri repo integration se alag.
- Ab 25 module import ho rahe hain; `verify` dobara **GREEN**:
  `registry 25811 tools, 0 unavailable`, `tool_specs 0 problems`, `resilience 20/20`,
  `empire 8990 rows, 1167 ops, gate GREEN`, `ledger` pass.
- Naya regression test: `tests/test_empire_missing25.py` — 25/25 modules import,
  `INFO` payload aur `*_run("demo")` → **3/3 OK**.
- Koi file delete nahi ki; sab additive.

## 5. Safety / undo

- Koi deletion nahi: sirf additive/targeted edits + backups.
- Dono repairs append-only audit log mein recorded hain.
- Sab changes git diff se reversible hain; backups upar diye gaye hain.
