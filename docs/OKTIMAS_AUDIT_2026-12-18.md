# OKTIMAS AUDIT — 2026-12-18 (evidence-based)

Hassan ka hukam: "dekho ke oktimas me kya kya error hai, kya kya fazool/basic hai,
phir usko delete ya sahi karo." Ye doc har claim ke saath command/finding deta hai —
koi andaza nahi.

## 1. Health gate (baseline)

`python scripts/verify.py --allow-onedrive` → **GREEN** (2026-12-17/18 runs):
registry 0 unavailable, resilience 20/20, empire invariants 0 failing, ledger ok.

## 2. Capability census — `python scripts/tool_census.py`

| | |
|---|---|
| total tools | **26,102** |
| unavailable modules | **0** |
| modules (brain + tools) | 17,069 `.py` files |

Har registered tool importable aur callable hai. Is hisse me koi error nahi mila.

## 3. Dead / unreachable code — `python scripts/dead_code_audit.py`

| | |
|---|---|
| production reachable | (see JSON) |
| UNREACHABLE | **10,560** |
| dynamic bridges (safe_import naming = LIVE) | **9,299** |
| safe quarantine candidates | **87** (2026-12-18 late run; 78 pehle) |

**Matlab:** 9,299 modules "dead" nahi hain — wo `lazy_bind`/`safe_import` naming
convention se live hote hain (audit unhe alag count karta hai). Asli review-able
candidates **87** hain (tracked + unchanged + kisi file me referenced nahi).

Ye 87 abhi **quarantine nahi kiye** — spot-check me pata chala ke in me se kai
`brain/` modules aise hain jo dynamic binding/data-driven load ho sakte hain, aur
workspace ka kuch hissa OneDrive cloud-stub hai jise ripgrep bhi fully read nahi
kar paya. Blind delete registry tod sakta hai. List:
`logs/audit_dead.json` → `quarantine_modules`.

## 4. Duplicates — SHA-256 over all `brain/*.py`

**0 duplicate groups** (17,069 files, koi do file bilkul same nahi).
Purane batches me generated modules hain lekin har slug ka content alag hai.

## 5. Debris (safely quarantined)

| file | kya tha | kahan gaya |
|---|---|---|
| `visa_test_out.txt` | 0-byte scratch | `_quarantine/audit_2026-12-18/` |
| `_audit.err` | 0-byte scratch | same |
| `_cleanup_dry.err` | 0-byte scratch | same |
| `_cleanup_dry.out` | 0-byte scratch | same |

Manifest (sha256 + restore path): `_quarantine/audit_2026-12-18/MANIFEST.json`.
**Delete nahi kiya — move kiya**, reversible.

## 6. Pre-commit / secrets — `python scripts/precommit_check.py --all`

```
precommit: 18585 file(s) checked (18585 python)
precommit: OK
```

Matlab: **syntax clean, koi secret leak nahi, guards pass** — 18,585 Python files
scan hue. (2026-12-18 22:00)

## 7. "Basic / placeholder" capability — honest assessment

- Har `brain/empire_*_integration.py` **native-offline tier** hai: deterministic
  planning/validation/estimation, upstream binary nahi chalata. Ye design hai,
  bug nahi — lekin iska matlab ye bhi hai ke 8,965+ empire rows me se koi bhi
  row upstream ka **asli** kaam nahi karta jab tak `execute` tier na bane.
- Ab `brain/empire_vendor_tier.py` + `brain/data/empire_vendor_650d.json` add hua
  hai: 554 clones se **licence/manifest/entrypoint facts**. Ye "kya hai is repo
  me" ka jawab deta hai — asli vendoring/execute tier ka pehla qadam.
- **Basic cheez:** jo tools sirf `{"ok": True}` return karte hain aur kuch nahi
  karte — inki ginti abhi nahi hui; agla kaam: registry-wide scan jisme har tool
  ko 1 real input par chalaya jaye aur output ka depth check ho.

## 8. Kya fix hua / kya baaki

**Fixed / improved aaj:**
1. Vendor tier (licence-aware facts for 554 clones) + 11 tests OK.
2. 0-byte debris quarantined (4 files, reversible).
3. Dead-code report JSON+MD generate kiya (78 candidates listed).

**Baaki (Hassan ka faisla chahiye):**
1. 78 quarantine candidates ko move karna — pehle cross-check chahiye (dynamic
   import se live ho sakte hain). Recommendation: ek-ek karke, verify GREEN ke
   saath.
2. "Stub tool" scan (jo tool kuch nahi karta) — naya script likhna hoga.
3. Execute tier (upstream asli binary/tool chalana) — sirf un repos ke liye
   jinki licence allow karti hai (`permissive-attribution` 282 rows ready hain).

## 9. Commands (reproduce)

```bash
python scripts/verify.py --allow-onedrive
python scripts/tool_census.py
python scripts/dead_code_audit.py --json logs/audit_dead.json --md docs/DEAD_CODE_2026-12-18.md
python scripts/precommit_check.py --all
python -m unittest tests.test_vendor_tier
```
