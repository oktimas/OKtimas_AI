# Wave D Upgrade — Result (entries 351-1061)

Ye doc us kaam ka verified result hai jo user ki 351-1061 repo list par hua:
pehle in 711 repos ke bridges sirf generic "api" adapters the (`available=False`,
koi package import nahi). Ab in me se har woh repo jiska asli PyPI package
verify hua, real package import karta hai.

## Kya kya hua

1. **URL audit** (`scripts/verify_repo_urls_c3.py`) — 711 GitHub URLs check hue.
   - Live: **707**
   - Rename ho chuke (canonical URL apply hua): **52**
   - Upstream delete (404, jaisa hai waisa rakha): **3** (469 AutoCodeRover,
     586 pandas-ta, 913 Stability-AI/stablediffusion)
   - Manual fix: 689 Tiledesk → `Tiledesk/tiledesk`
   - Report: `docs/REPO_URL_AUDIT_C3.md`, data: `docs/repo_url_check_c3.json`

2. **PyPI mapping** (`scripts/resolve_pypi_c3.py`, `scripts/apply_pypi_c3.py`) —
   har row ka asli package dhoonda. Mapping tabhi accept hui jab PyPI metadata me
   wahi GitHub repo link mila, ya hand-verified override tha. Same-naam ke galat
   packages (ripgrep, Rails, CesiumJS, Hyperledger Fabric, BullMQ, Kestra, ...)
   REJECT list se hata diye gaye.
   - `kind="py"` (real import): **231 / 711**
   - `kind="api"` (service/CLI adapter): **480**
   - Data: `docs/pypi_resolution_c3.json`, table: `docs/PYPI_WAVE_D.md`

3. **Bridges regenerate** — 223 generic api bridges ko optional-dependency py
   bridges bana diya; 8 hand-written richer bridges (jaise `pyod`) chhode gaye.

4. **Crash fix** — smoke test me pakda gaya ke `rembg` import par `SystemExit`
   raise karta hai jo `except Exception` se nahi pakda jata (poore agent process
   ko gira sakta tha). Wave D ke 224 bridges ke import guard ko
   `except BaseException` par harden kiya, aur template (`build_repo_wave_151_300.py`)
   bhi update kiya taake aage regenerated bridges safe hon.

5. **Installs** (`--only-binary=:all:`, cache D:/pipcache, temp D:/tmp)
   - 35 packages try kiye, **30 install OK**
   - Fail: `ta`, `skfolio`, `zarr`, `anndata`, `cirq` (Python 3.15 wheels /
     dependency resolution)
   - Side effect: pip ne `autograd` 1.9.1 uninstall kar diya tha → lock ke mutabiq
     wapas install kiya (`requirements.lock.txt` intact)

## Verified status (measured)

| Metric | Value |
|---|---|
| Catalog rows | 711 |
| Bridge files present | 711 |
| py bridges (real package import) | 231 |
| py actually importable now | **61** |
| api adapters (honest `available=False`) | 480 |
| Ready bridges via `stack_summary()` | 45 → **61 se zyada installs ke baad** |

`docs/REPO_WAVES_AVAILABILITY.md` me Wave D row: `711 | 231 | 64 | 480 | 0 | 0`
(64 = `find_spec` se module present; 61 actually import hote hain).

## Honest limits

- 170 py packages install nahi hue: heavy GPU/research stack (torch, CUDA,
  genome, chemistry), ya Python 3.15 ke liye wheels nahi. Bridges in par
  imandari se `available=False` dete hain — koi fake success nahi.
- 480 api adapters ko chalane ke liye upstream service ka endpoint env var
  chahiye (jaise `KONG_ADMIN_URL`), tab tak wo no-op hain.
- Licence values PyPI metadata se aaye (jo mile); jahan nahi mila wahan
  `unverified` hi hai — upstream confirm karna baqi hai.

## Dobara chalane ka tareeqa

```bash
python -B scripts/verify_repo_urls_c3.py
python -B scripts/resolve_pypi_c3.py --retry-unresolved
python -B scripts/apply_pypi_c3.py
python -B scripts/apply_repo_renames_c3.py
python -B scripts/build_repo_wave_d.py --check
python -B scripts/wave_availability_report.py --write
python -B scripts/verify_repo_coverage.py
python -B scripts/precommit_check.py --all
```
