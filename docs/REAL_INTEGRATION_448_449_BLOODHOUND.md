# Real Integration #448–#449 — BloodHound / SharpHound AD Export Analysis (defensive)

**Date:** 2026-12-20 · **Status:** ✅ clean-room offline analyzer, tests green
**Module:** `brain/ad_analysis_integration.py` · **Tests:** `tests/test_ad_analysis_real.py`
**Repos:** SpecterOps/BloodHound · SpecterOps/SharpHound

---

## 1. Approach (safety first)

BloodHound/SharpHound active AD collection tools hain — OKTIMAS safety policy ke
mutabiq **defensive analysis only**: ye module system se connect nahi karta,
sirf **pehle se export kiye gaye JSON** (users.json / groups.json / computers.json /
domains.json) ko offline parse karke AD hygiene findings deta hai.

Supported export shapes: JSON array, `{"data": [...]}`, single record, file path,
ya directory of SharpHound JSON files.

## 2. Capabilities

| Function | Kaam |
|---|---|
| `bloodhound_summarize(data)` | ObjectType counts |
| `bloodhound_find_kerberoastable(data)` | `hasspn` users (SPN exposure) |
| `bloodhound_find_asrep_roastable(data)` | `dontreqpreauth` users |
| `bloodhound_find_unconstrained_delegation(data)` | `unconstraineddelegation` accounts |
| `bloodhound_find_privileged(data)` | `admincount` records |
| `bloodhound_analyze_export(path_or_text)` | full analysis (path/JSON/dict) |
| `bloodhound_analyze_directory(dir)` | SharpHound export folder (merges files) |

## 3. Verification

```
python -m unittest discover -s tests -p "test_ad_analysis_real.py" -v
-> Ran 10 tests ... OK
```

## 4. Limits

- BloodHound Cedar/legacy graph edge analysis (attack path queries) nahi — sirf
  property-based hygiene findings.
- Collector (SharpHound) active run nahi — defensive policy.
