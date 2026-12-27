# EMPIRE BATCH 650F — self-hosting / database / security / messaging (2026-12-16)

Hassan ki 650F list (#1–#650) — self-hosting stacks, databases, messaging,
http clients, web frameworks, supply-chain/security, DFIR/forensics, payments,
observability, kubernetes, industrial SCADA, OS/kernel tooling.

Sab **native-offline tier**: OKTIMAS khud planning / validation / estimation
karta hai; upstream ka source **copy nahi** hota (attribution-only).

---

## 1. Source of truth

| | |
|---|---|
| List file | `brain/data/empire_user_list_650f.txt` — 650 rows, exact, never renumbered |
| Loader | `brain/user_batch_650f.py` (LIST_ID `650F`, EXPECTED_COUNT 650) |
| Specs | `brain/lesson_650f_specs.py` (curated per-row domain + summary) |
| Programme | `brain/programme_lesson_650f.py` |

## 2. Resolution honesty

| outcome | rows |
|---|---|
| koi real repo (direct) | **650** |
| flagged "check karo" (`q`) | 73 |
| no-upstream | **0** |
| unique slugs | 650 → manifest me **525** (125 rows pehle ki lists ka hissa) |

## 3. Licence truth (file proof)

Global file-proof pass (`scripts/licence_file_proof.py`) ne har row ki asli
LICENSE file parhi — `HEAD` ref se, audited classifier ke sath.

| | |
|---|---|
| verified (**file se parhi**) | **411 / 525** |
| `none` (LICENSE file hi nahi) | 114 — verified **nahi** kaha gaya |
| MIT / Apache-2.0 | 198 / 132 |
| BSD-3 / BSD-2 / MPL-2.0 | 27 / 16 / 16 |
| AGPL-3.0 / GPL-3.0 / GPL-2.0 / ISC | 11 / 5 / 2 / 3 |

**Copyleft verdict:** koi upstream code copy nahi hota, is liye AGPL/GPL rows
sirf attribution ke paband hain — integration legal hai.

## 4. Kya add hua

* **525 native modules** `brain/empire_<owner>_<repo>_integration.py`
  (har row ke liye — 0 missing, `brain.empire_repos.tools()` me khud register).
* **Naye domains/ops zero** — 53 domains sab pehle se programme me thay, is liye
  naya algorithm code likhne ki zaroorat nahi hui (duplication zero).
* `tests/test_empire_batch_650f.py` — 14 tests (list/specs/canon/manifest/
  module-contract/licence honesty).
* `docs/EMPIRE_BATCH_650F_INTEGRATION.md` (ye file).

## 5. Agent kaise use kare

```python
from brain.tool_registry import TOOLS
TOOLS["empire_<owner>_<repo>"]["func"]("demo")     # per-repo capability
```

Ops `brain.empire_repos.run_op` se shared engines par jate hain — deterministic,
offline, no install.

## 6. Evidence

```
python -m unittest tests.test_empire_batch_650f          # 14/14 OK (2026-12-16 01:01)
```

## 7. Limitations (honest)

1. **Clones**: is batch ke source trees clone nahi hue — drives bhare hue hain
   (D: 6.83 GB free). Integration metadata + capability tier par hai.
2. 114 rows ka licence legally unresolved (LICENSE file nahi) — upstream code
   copy karna in par mana hai.
3. Ops deterministic planning/validation hain, upstream binary nahi chalate.
