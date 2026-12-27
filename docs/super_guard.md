# OKTIMAS Super Guard — usage guide (2026-10-30)

**Origin:** superuser kernel (Apache-2.0) port — provenance:
`external/superuser/ORIGIN.md` (canonical LICENSE bytes-identical).
Module: `brain/super_guard.py` (tool #236 `super_guard`). Stdlib + PyYAML
(optional, fallback env-only config). Zero SaaS.

Deepguards ka chain ab OKTIMAS mein:
1. **Trust Engine** (#235 `trust`) — agents ki ladder governance (agentguard port)
2. **Super Guard** (#236 `super_guard`) — tool-calls ki policy choke-point (superuser port)
3. Approval System — human `confirm` prompts (existing)

## Kya karta hai
Har `run_tool()` call ke through (pre-hook + post-hook):
- **Hard denylist** — `rm -rf /`, `mkfs`, fork bomb, `format c:`,
  `vssadmin delete shadows` ... (22 patterns: 11 upstream + 11 OKTIMAS).
  CRITICAL patterns **kisi bhi** string arg mein aaye to scan.
- **Risk classify** — ApprovalSystem lists reuse (no duplicate):
  HIGH = `lock_pc`/`cu_do`/risky-keywords…, LOW = AUTO_APPROVED, MEDIUM = unclassified,
  CRITICAL via `tool_risks` YAML map.
- **Append-only redacted audit** — `brain/data/super_guard_audit.jsonl`
  (token/password/api_key/secret/authorization/private_key/cookie/… →
  `***REDACTED***`), thread-safe, every invocation audited (validation-rejects bhi).
- **Structured verdicts** — `{action, risk, reasons, denied_pattern, message}`.

## Modes (Hassan ka rule: "do not break existing features")
- **monitor (DEFAULT)** — kuch nahi tootta: denylist-hit allow + flag
  (`monitor_would_block`), HIGH/MEDIUM calls allow + flag, sab audit rows
  likh dete hain. Fail-open.
- **enforce** — fail-closed: denylist → `⛔ SUPER GUARD [denied]`,
  risk >= `approval_required_at` (default MEDIUM) → approval_required
  (re-call confirm=True ya OKTIMAS approval flow), inspect errors block.
- Runtime flip: `run_tool("super_guard", op="set_mode", mode="enforce")`.
- Config: `OKTIMAS_SUPER_GUARD_MODE`, `_APPROVAL_AT`, `_AUDIT_LOG`,
  `_HUMAN_OWNER`, `_CONFIG` (YAML file — denylist EXTEND not replace).

## Tool #236 ops
```
run_tool("super_guard", op="check")
run_tool("super_guard", op="config_show")     # full status + env names
run_tool("super_guard", op="denylist")        # 3 groups ka list
run_tool("super_guard", op="audit_tail", limit=20)   # JSON rows
run_tool("super_guard", op="audit", limit=20)        # human-readable
run_tool("super_guard", op="risk", tool="cu_do")
run_tool("super_guard", op="verify", tool="tg",
         args='{"command": "echo hi"}', confirm="1")  # pre-check NO exec
run_tool("super_guard", op="set_mode", mode="enforce") # logged flip
```

## Tests
`tests/test_super_guard.py` — **39/39 OK** (upstream parity + OKTIMAS
wiring). Suite: 584 tests expected (545 + 39).

## Wiring architecture (single policy path)
```
run_tool(name, **kwargs)
 ├─ prehook (SuperGuard.evaluate): pre-inspect → denylist → approval gate
 │   └─ verdict ≠ allow → "⛔ SUPER GUARD ..." (evaluate ki audit row)
 ├─ validate_tool_arguments (❌ Unknown/Invalid → posthook error-row)
 ├─ func(**kwargs)
 └─ posthook: success | error(❌-prefixed) audit row
```
Confirm rule: tool jo `confirm` param declare karta hai → func ko bhi
milta hai aur guard bhi usi value se gate. Declare na karta → hook pop
(validation clean), guard phir bhi gate use karta hai.

## Future hooks
`pre_inspector`/`post_inspector` pluggable — Trust Engine `is_allowed`
wire (agent quarantine → pre-block), content scanners, etc. Default:
no inspector → `protected: false` (silent gap NAHI).
