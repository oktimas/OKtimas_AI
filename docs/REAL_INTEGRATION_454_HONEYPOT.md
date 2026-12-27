# Real Integration #454 — Cowrie Honeypot Log Analysis (defensive)

**Date:** 2026-12-20 · **Status:** ✅ clean-room offline analyzer, tests green
**Module:** `brain/honeypot_integration.py` · **Tests:** `tests/test_honeypot_real.py`
**Repos:** cowrie/cowrie · telekom-security/tpotce (T-Pot same JSON-lines format)

---

## 1. Approach

Cowrie JSON-lines logs (`eventid`, `src_ip`, `username`, `password`, `input`,
`session`, `timestamp`) ko offline parse/analyse karta hai — koi network connect
nahi. **Passwords kabhi return nahi hote** (sirf `password_present` flag).

## 2. Capabilities

| Function | Kaam |
|---|---|
| `cowrie_summarize(source)` | event counts, sessions, top IPs |
| `cowrie_login_attempts(source, limit)` | failed/success attempts (masked) |
| `cowrie_commands(source, limit)` | `cowrie.command.input` commands |
| `cowrie_top_commands(source, limit)` | frequency ranking |
| `cowrie_iocs(source)` | unique source IPs + usernames |

`source` = JSON-lines string, list of dicts, or file path.

## 3. Verification

```
python -m unittest discover -s tests -p "test_honeypot_real.py" -v
-> Ran 7 tests ... OK
```

## 4. Limits

- Cowrie format ke known eventids focus; Dionaea/Conpot log formats abhi alag
  parsers nahi (same pattern se extend ho sakte hain).
- T-Pot aggregated logs same Cowrie JSON lines hain — is liye reusable.
